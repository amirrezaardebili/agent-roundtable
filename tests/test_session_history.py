import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/'plugins/agent-roundtable/skills/roundtable/scripts/session-history.py'

def sample():
    return {'status':'incomplete','planned_calls':5,'attempted_calls':2,'topic':'secret-topic',
            'roster':[{'role':'roundtable_backend','state':'received','enabled':True},
                      {'role':'custom-secret-label','state':'not_attempted','enabled':True},
                      {'role':'roundtable_frontend','state':'failed','enabled':True},
                      {'role':'roundtable_qa','state':'disabled','enabled':False}],
            'records':[{'role':'roundtable_backend','stage':'independent','status':'ok','text':'private response','usage':{'input_tokens':2,'output_tokens':3,'total_tokens':5}},
                       {'role':'roundtable_frontend','stage':'independent','status':'failed','error':'secret error','provider':'secret provider'}]}

if os.name == 'posix':
    class SessionHistoryTests(unittest.TestCase):
        def setUp(self):
            self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
            self.root=Path(self.tmp.name).resolve(); self.report=self.root/'report.json'; self.history=self.root/'history'
            self.report.write_text(json.dumps(sample()))
        def run_cli(self,*args,ok=True):
            p=subprocess.run([sys.executable,'-B',str(SCRIPT),*map(str,args)],capture_output=True,text=True,timeout=10)
            self.assertEqual(p.returncode,0 if ok else 2,p.stdout+p.stderr)
            if ok:return json.loads(p.stdout)
            self.assertNotIn('secret',p.stdout+p.stderr)
        def save(self):return self.run_cli('save','--report',self.report,'--history',self.history,'--confirm-write')
        def test_explicit_consent_and_no_raw_content(self):
            self.run_cli('save','--report',self.report,'--history',self.history,ok=False); self.assertFalse(self.history.exists())
            envelope=self.save(); stored=(self.history/'snapshot-0001.json').read_text()
            for private in ('secret-topic','custom-secret-label','private response','secret error','secret provider'):
                self.assertNotIn(private,stored)
            self.assertEqual(envelope['payload']['records'][1]['total_tokens'],None)
            self.assertEqual(envelope['payload']['records'][0]['total_tokens'],5)
            self.assertEqual(self.history.stat().st_mode&0o777,0o700)
        def test_plan_completed_not_repeated_and_unknown_stage(self):
            self.save(); plan=self.run_cli('plan','--history',self.history)
            self.assertFalse(plan['dispatch_authorized']); self.assertEqual(plan['items'],[
                {'role':'role-001','stage':None,'state':'not_attempted','action':'review'},
                {'role':'roundtable_frontend','stage':'independent','state':'failed','action':'review'}])
        def public_sample(self):
            r=sample();r["roster"][1]["role"]="roundtable_cto";r["roster"][3]["role"]="roundtable_qa_lead";self.report.write_text(json.dumps(r));return r
        def test_chain_tamper_and_unknown_usage(self):
            self.public_sample();one=self.save(); two=self.save(); self.assertEqual(two['payload']['previous_sha256'],one['sha256'])
            p=self.history/'snapshot-0001.json'; p.write_text(p.read_text().replace('"total_tokens":5','"total_tokens":6'))
            self.run_cli('view','--history',self.history,ok=False)
            self.run_cli('save','--report',self.report,'--history',self.history,'--confirm-write',ok=False)
        def test_forged_records_and_privacy_refusal(self):
            r=sample();r['records'].append(r['records'][0]);r['attempted_calls']=3;self.report.write_text(json.dumps(r))
            self.run_cli('save','--report',self.report,'--history',self.history,'--confirm-write',ok=False);self.assertFalse(self.history.exists())
            self.report.write_text(json.dumps(sample())); self.history.mkdir(mode=0o755)
            self.run_cli('save','--report',self.report,'--history',self.history,'--confirm-write',ok=False)
        def test_symlink_and_oversize(self):
            other=self.root/'other';other.mkdir();self.history.symlink_to(other,target_is_directory=True)
            self.run_cli('save','--report',self.report,'--history',self.history,'--confirm-write',ok=False);self.assertFalse(list(other.iterdir()))
            self.history.unlink();self.report.write_bytes(b' '*((16*1024*1024)+1))
            self.run_cli('save','--report',self.report,'--history',self.history,'--confirm-write',ok=False)
        def test_non_session_folder_refused(self):
            self.history.mkdir(mode=0o700);marker=self.history/'notes.txt';marker.write_text('private unrelated')
            self.run_cli('list','--history',self.history,ok=False); self.assertEqual(marker.read_text(),'private unrelated')
        def test_completed_cannot_regress_or_plan_from_stale_snapshot(self):
            self.public_sample();self.save(); self.save()
            self.run_cli('plan','--history',self.history,'--sequence',1,ok=False)
            r=self.public_sample();r['records'][0]['status']='failed';self.report.write_text(json.dumps(r))
            self.run_cli('save','--report',self.report,'--history',self.history,'--confirm-write',ok=False)
            self.assertEqual(len(list(self.history.iterdir())),2)
        def test_empty_complete_report_and_invalid_token_evidence_rejected(self):
            self.report.write_text(json.dumps({'status':'complete','roster':[],'records':[]}))
            self.run_cli('save','--report',self.report,'--history',self.history,'--confirm-write',ok=False)
            r=sample();r['records'][0]['usage']['total_tokens']=7;self.report.write_text(json.dumps(r))
            self.run_cli('save','--report',self.report,'--history',self.history,'--confirm-write',ok=False)
        def test_custom_alias_history_cannot_be_extended_or_join_public_chain(self):
            r=sample();r['roster'][1]['role']='private-a'
            r['roster'].append({'role':'private-b','state':'not_attempted','enabled':True})
            self.report.write_text(json.dumps(r));self.save()
            r['roster'][1],r['roster'][-1]=r['roster'][-1],r['roster'][1]
            self.report.write_text(json.dumps(r))
            self.run_cli('save','--report',self.report,'--history',self.history,'--confirm-write',ok=False)
            self.assertEqual(len(list(self.history.iterdir())),1)
            self.public_sample()
            self.run_cli('save','--report',self.report,'--history',self.history,'--confirm-write',ok=False)
            self.history=self.root/'public-history';self.save()
            self.report.write_text(json.dumps(sample()))
            self.run_cli('save','--report',self.report,'--history',self.history,'--confirm-write',ok=False)
        def test_complete_rejects_failed_roster_and_api_moderator_missing(self):
            r={'status':'complete','attempted_calls':1,'planned_calls':1,
               'roster':[{'role':'roundtable_backend','state':'failed','enabled':True}],
               'records':[{'role':'roundtable_backend','stage':'independent','status':'ok','text':'synthetic'}]}
            self.report.write_text(json.dumps(r))
            self.run_cli('save','--report',self.report,'--history',self.history,'--confirm-write',ok=False)
            r['roster'][0]['state']='received';r['distinct_successful_panel_models']=2
            self.report.write_text(json.dumps(r))
            self.run_cli('save','--report',self.report,'--history',self.history,'--confirm-write',ok=False)
            del r['distinct_successful_panel_models']
            self.report.write_text(json.dumps(r));self.save()
        def test_conflicting_token_total_refused_and_null_preserved(self):
            r=sample();u=r['records'][0]['usage'];u['conflicting_total']=True
            self.report.write_text(json.dumps(r))
            self.run_cli('save','--report',self.report,'--history',self.history,'--confirm-write',ok=False)
            u['total_tokens']=None;u['conflicting_total']='true'
            self.report.write_text(json.dumps(r))
            self.run_cli('save','--report',self.report,'--history',self.history,'--confirm-write',ok=False)
            u['conflicting_total']=True;self.report.write_text(json.dumps(r))
            record=self.save()['payload']['records'][0]
            self.assertIsNone(record['total_tokens']);self.assertTrue(record['conflicting_total'])
        def test_digest_recomputed_does_not_authorize_unrecognized_payload(self):
            import hashlib
            value=self.save();value['payload']['topic']='private-marker'
            value['sha256']=hashlib.sha256(json.dumps(value['payload'],ensure_ascii=True,separators=(',',':'),sort_keys=True).encode('ascii')).hexdigest()
            (self.history/'snapshot-0001.json').write_text(json.dumps(value))
            self.run_cli('view','--history',self.history,ok=False)
        def test_no_network_or_subprocess_in_session_functions(self):
            import importlib.util
            from unittest.mock import patch
            spec=importlib.util.spec_from_file_location('history', SCRIPT)
            mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
            with patch('socket.socket.connect',side_effect=AssertionError('unexpected network')), \
                 patch('subprocess.Popen',side_effect=AssertionError('unexpected process')):
                evidence=mod.save(mod.load_report(self.report),self.history)
                self.assertFalse(mod.plan(evidence)['dispatch_authorized'])

else:
    class UnsupportedSessionHistoryTests(unittest.TestCase):
        def test_cli_refuses_all_commands_without_mutating_selected_paths(self):
            with tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp).resolve()
                report=root/'report.json'; report.write_text(json.dumps(sample()))
                history=root/'history'
                original=report.read_bytes()
                args_by_command=(
                    ('save','--report',str(report),'--history',str(history),'--confirm-write'),
                    ('list','--history',str(history)),
                    ('view','--history',str(history)),
                    ('plan','--history',str(history)),
                )
                for args in args_by_command:
                    with self.subTest(command=args[0]):
                        proc=subprocess.run([sys.executable,'-B',str(SCRIPT),*args],
                                            capture_output=True,text=True,timeout=10)
                        self.assertEqual(proc.returncode,2,proc.stdout+proc.stderr)
                        self.assertIn('Session history refused',proc.stderr)
                        self.assertEqual(proc.stdout,'')
                        self.assertNotIn('secret',proc.stderr)
                        self.assertFalse(history.exists())
                        self.assertEqual(report.read_bytes(),original)

class SessionHistoryCapabilityRefusalTests(unittest.TestCase):
    def test_refusal_precedes_content_read_write_or_network(self):
        import contextlib
        import importlib.util
        import io
        from unittest.mock import patch
        spec=importlib.util.spec_from_file_location('history', SCRIPT)
        mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve()
            report=root/'report.json'; report.write_text(json.dumps(sample()))
            history=root/'history'; history.mkdir()
            marker=history/'snapshot-0001.json'; marker.write_text('private synthetic marker')
            original=report.read_bytes(),marker.read_bytes()
            commands=(
                ['save','--report',str(report),'--history',str(history),'--confirm-write'],
                ['list','--history',str(history)],
                ['view','--history',str(history)],
                ['plan','--history',str(history)],
            )
            # Exercise an unsupported descriptor-relative capability even on
            # POSIX. On Windows the real platform guard also applies.
            with patch.object(mod.os,'supports_dir_fd',set()), \
                 patch.object(mod,'read_file',side_effect=AssertionError('unexpected content read')), \
                 patch.object(mod.os,'open',side_effect=AssertionError('unexpected file open')), \
                 patch.object(mod.os,'mkdir',side_effect=AssertionError('unexpected write')), \
                 patch('socket.socket.connect',side_effect=AssertionError('unexpected network')), \
                 patch('subprocess.Popen',side_effect=AssertionError('unexpected process')):
                for args in commands:
                    with self.subTest(command=args[0]):
                        out,err=io.StringIO(),io.StringIO()
                        with contextlib.redirect_stdout(out),contextlib.redirect_stderr(err):
                            self.assertEqual(mod.main(args),2)
                        self.assertEqual(out.getvalue(),'')
                        self.assertIn('Session history refused',err.getvalue())
                        self.assertNotIn('secret',err.getvalue())
            self.assertEqual((report.read_bytes(),marker.read_bytes()),original)
            self.assertEqual(list(history.iterdir()),[marker])
