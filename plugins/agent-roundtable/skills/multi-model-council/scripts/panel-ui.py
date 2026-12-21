#!/usr/bin/env python3
"""Optional local desktop UI for an explicitly authorized multi-model panel."""
import importlib.util
import json
import os
from pathlib import Path
import queue
import threading
import sys
import council

PROVIDERS = tuple(council.PROVIDERS)


def checked_panel(raw, topic):
    if not isinstance(topic,str) or not topic.strip() or len(topic)>council.MAX_PROMPT:
        raise ValueError("Enter a nonempty topic within the supported size.")
    if council.redact(topic,[])!=topic:
        raise ValueError("Possible secret in topic.")
    if isinstance(raw,dict) and isinstance(raw.get("participants"),list):
        for index,p in enumerate(raw["participants"]+[raw.get("moderator")]):
            name="Moderator" if index==len(raw["participants"]) else f"Participant {index+1}"
            if isinstance(p,dict):
                model=p.get("model")
                if not isinstance(model,str) or not council.MODEL.fullmatch(model) or model.startswith("REPLACE_WITH_"):
                    raise ValueError(name+": enter a valid exact model ID.")
    config=council.validate_config(raw)
    return config


def preview_panel(raw, topic):
    cfg=checked_panel(raw,topic)
    active=cfg["participants"]+[cfg["moderator"]]
    lines=["OFFLINE PREVIEW · no requests or stored credentials read",
           f"Mode: {cfg['mode']} • challenge rounds: {cfg['rounds']}",
           "External providers: "+", ".join(sorted({p["provider"] for p in active})),
           "Maximum requests: "+str(cfg["planned_calls"]),
           "Output token ceiling per call: "+str(cfg["max_output_tokens"]),
           "Total requested output-token ceiling: "+str(cfg["planned_calls"]*cfg["max_output_tokens"]),
           "Input tokens also incur costs. These limits are not prices or actual token usage.",
           "", "Participant roles (enabled; challenge membership):"]
    for p in cfg["participants"]:
        lines.append(f"• {p['role']} — {p['provider']} / {p['model']} — challenge: {'yes' if p['role'] in cfg['challenge_roles'] else 'no'}")
    for p in cfg.get("disabled_participants",[]):
        lines.append(f"• Disabled: {p['role']} — {p['provider']} / {p['model']} (no calls)")
    p=cfg["moderator"]
    lines.extend(["",f"Moderator: {p['role']} — {p['provider']} / {p['model']}",
                  "", "Exact topic for sharing:",topic,"",
                  "Only the named providers receive the topic and may receive bounded excerpts of peer responses. Provider billing and retention apply. Review the exact panel and topic before approval."])
    return "\n".join(lines)


def preflight_panel(raw, topic, provider_keys):
    """Validate all required local key slots without requests or mutation."""
    cfg=checked_panel(raw,topic)
    if not isinstance(provider_keys,dict) or set(provider_keys)-set(PROVIDERS):
        raise ValueError("Invalid key slots.")
    for provider,value in provider_keys.items():
        if not isinstance(value,str) or len(value)>4096:
            raise ValueError("Invalid key slot for "+provider+".")
    required={p["provider"] for p in cfg["participants"]+[cfg["moderator"]]}
    invalid=[]
    for provider in sorted(required):
        value=provider_keys.get(provider)
        if not value or any(ord(c)<33 or ord(c)>126 for c in value):
            invalid.append(provider)
    if invalid:
        raise ValueError("Missing or invalid required key slot: "+", ".join(invalid)+".")
    if any(p["key_env"]!=council.PROVIDERS[p["provider"]][1] for p in cfg["participants"]+[cfg["moderator"]]):
        raise ValueError("Only dedicated provider key slots are supported.")
    entered=[v for v in provider_keys.values() if v]
    if council.redact(topic,entered)!=topic or any(
        council.redact(p["role"],entered)!=p["role"] or council.redact(p["model"],entered)!=p["model"]
        for p in cfg["participants"]+[cfg["moderator"]]+cfg.get("disabled_participants",[])):
        raise ValueError("Possible credential in topic or panel label; remove it before approval.")
    return cfg


def sanitize(value,secrets):
    # Preserve JSON structure while defensively redacting literal string data.
    if isinstance(value,str):
        return council.redact(value,secrets)
    if isinstance(value,list):
        return [sanitize(v,secrets) for v in value]
    if isinstance(value,dict):
        clean={}
        for key,v in value.items():
            safe=council.redact(key,secrets)
            if safe in clean:
                raise ValueError("Cannot safely represent report labels.")
            clean[safe]=sanitize(v,secrets)
        return clean
    return value


def run_panel_result(raw, topic, provider_keys, *, confirmed=False, ask=None):
    """Return inert Markdown and defensive JSON from one approved panel."""
    if confirmed is not True:
        raise ValueError("Explicit sharing and cost consent required.")
    cfg=preflight_panel(raw,topic,provider_keys)
    required={p["provider"] for p in cfg["participants"]+[cfg["moderator"]]}
    keys={council.PROVIDERS[provider][1]:provider_keys[provider] for provider in required}
    entered=[v for v in provider_keys.values() if v]
    try:
        provider_ask=ask if ask is not None else council.ask_provider
        result=council.deliberate(cfg,topic,
            lambda role,system,prompt,limit:provider_ask(role,system,prompt,limit,keys),entered)
        text=council.redact(council.render_markdown(cfg,result),entered)
        return text,sanitize(result,entered)
    finally:
        keys.clear()
        entered.clear()


def run_panel(raw, topic, provider_keys, *, confirmed=False, ask=None):
    """Backward-compatible inert-text interface."""
    text,_=run_panel_result(raw,topic,provider_keys,confirmed=confirmed,ask=ask)
    return text


class ReviewGate:
    """A preview unlocks execution only for the reviewed panel and topic."""
    def __init__(self):
        self.confirming=False
        self.revision=0
        self.invalidate()

    @staticmethod
    def signature(raw,topic):
        return json.dumps(raw,sort_keys=True,ensure_ascii=False),topic

    def remember(self,raw,topic):
        self.revision+=1
        self.pending=self.signature(raw,topic)

    def invalidate(self):
        self.revision+=1
        self.pending=None

    def ready(self,raw,topic,topic_confirmed,sharing_confirmed):
        return (topic_confirmed is True and sharing_confirmed is True and
                self.pending==self.signature(raw,topic))

    def authorize(self,snapshot,read_keys,read_consents,confirm):
        """Obtain one exact approved snapshot, or fail closed during a nested modal."""
        if self.confirming:
            self.invalidate()
            raise ValueError("A confirmation is already in progress. Create a fresh preview.")
        self.confirming=True
        approved=False
        keys={}
        try:
            raw,topic=snapshot()
            sig=self.signature(raw,topic)
            # Copy the configuration and credentials before the modal. The
            # UI may have a nested event loop; mutable data must not leak through.
            raw=json.loads(sig[0])
            keys=dict(read_keys())
            if not self.ready(raw,topic,*read_consents()):
                raise ValueError("Create a fresh preview and explicitly approve both statements.")
            revision=self.revision
            preflight_panel(raw,topic,keys)
            if confirm() is not True:
                return None
            fresh_raw,fresh_topic=snapshot()
            fresh_keys=dict(read_keys())
            try:
                if (self.revision!=revision or self.signature(fresh_raw,fresh_topic)!=sig
                        or fresh_keys!=keys or not self.ready(fresh_raw,fresh_topic,*read_consents())):
                    raise ValueError("Panel, key slots, topic or consent changed during confirmation. Create a fresh preview.")
                preflight_panel(raw,topic,keys)
            finally:
                fresh_keys.clear()
            self.invalidate()
            approved=True
            return raw,topic,keys
        except Exception:
            self.invalidate()
            raise
        finally:
            self.confirming=False
            if not approved: keys.clear()


def export_report(report, path):
    """Write sanitized panel data as private JSON or a local inert HTML snapshot."""
    if not isinstance(report,dict) or not isinstance(report.get("records"),list):
        raise ValueError("No report available.")
    path=Path(path).expanduser()
    suffix=path.suffix.lower()
    if suffix not in (".json",".html") or path.is_symlink() or not path.parent.is_dir():
        raise ValueError("Choose a new JSON or HTML path in an existing private directory.")
    parent=path.parent.resolve()
    # Do not publish reports into a Git checkout (including worktree .git files).
    for directory in (parent,*parent.parents):
        marker=directory/".git"
        if marker.is_symlink() or marker.is_file() or (marker/"HEAD").exists():
            raise ValueError("Choose a private directory outside Git checkouts.")
    safe=sanitize(report,[])
    if safe!=report:
        raise ValueError("Possible credential pattern in report; export refused.")
    if suffix==".html":
        # Use the same sibling renderer in a checkout or project installation.
        # No runtime dependency, browser launch, intermediate report file or request.
        renderer=Path(__file__).resolve().parents[2]/"roundtable"/"scripts"/"render-report.py"
        if not renderer.is_file():
            raise ValueError("The offline renderer is unavailable; use JSON export instead.")
        spec=importlib.util.spec_from_file_location("_roundtable_offline_renderer",renderer)
        if spec is None or spec.loader is None:
            raise ValueError("The offline renderer is unavailable; use JSON export instead.")
        module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        payload=module.render(safe).encode("utf-8")
    else:
        payload=(json.dumps(safe,ensure_ascii=True,indent=2)+"\n").encode("utf-8")
    fd=os.open(parent/path.name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,"O_NOFOLLOW",0),0o600)
    with os.fdopen(fd,"wb") as stream:
        stream.write(payload)


def launch():
    # Keep Tk optional: helpers and headless tests need no Tk or window server.
    try:
        import tkinter as tk
        from tkinter import ttk, messagebox, filedialog
        from tkinter.scrolledtext import ScrolledText
        root=tk.Tk()
    except Exception:
        print("Desktop UI unavailable. Install Python with Tk support or use the existing council CLI.",file=sys.stderr)
        return 2

    root.title("Agent Roundtable · Model panel")
    root.geometry("1000x840")
    root.minsize(750,650)
    root.columnconfigure(0,weight=1)
    root.rowconfigure(1,weight=1)
    header=ttk.Frame(root,padding=(14,12))
    header.grid(row=0,column=0,sticky="ew")
    ttk.Label(header,text="Agent Roundtable · Model panel",font=("",16,"bold")).pack(anchor="w")
    ttk.Label(header,text="Optional API mode · configure locally, review, then choose whether to run once").pack(anchor="w")
    ttk.Label(header,text="Preview and export use no provider requests. Running may cost money; keys are not stored.").pack(anchor="w")
    notebook=ttk.Notebook(root)
    notebook.grid(row=1,column=0,sticky="nsew",padx=12,pady=4)
    setup_page=ttk.Frame(notebook)
    setup_page.columnconfigure(0,weight=1);setup_page.rowconfigure(0,weight=1)
    canvas=tk.Canvas(setup_page,highlightthickness=0,background=ttk.Style().lookup("TFrame","background"))
    scrollbar=ttk.Scrollbar(setup_page,orient="vertical",command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.grid(row=0,column=0,sticky="nsew");scrollbar.grid(row=0,column=1,sticky="ns")
    setup=ttk.Frame(canvas,padding=10)
    content_id=canvas.create_window(0,0,anchor="nw",window=setup)
    setup.bind("<Configure>",lambda _event:canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.bind("<Configure>",lambda event:canvas.itemconfigure(content_id,width=event.width))
    review=ttk.Frame(notebook,padding=10)
    result_tab=ttk.Frame(notebook,padding=10)
    notebook.add(setup_page,text="1. Configure panel")
    notebook.add(review,text="2. Topic and approval")
    notebook.add(result_tab,text="3. Report")
    setup.columnconfigure(0,weight=1)
    table=ttk.LabelFrame(setup,text="Participant roles (2–8 enabled)",padding=8)
    table.grid(row=0,column=0,sticky="ew",pady=(0,8))
    table.columnconfigure(2,weight=1)
    table.columnconfigure(4,weight=1)
    for i,title in enumerate(("Use","Critique","Role label","Provider","Exact model ID")):
        ttk.Label(table,text=title).grid(row=0,column=i,sticky="w",padx=3)
    slots=[]
    for i in range(8):
        enabled=tk.BooleanVar(value=i<2)
        critique=tk.BooleanVar(value=i<2)
        role=tk.StringVar(value=f"Specialist {i+1}")
        provider=tk.StringVar(value=PROVIDERS[i%len(PROVIDERS)])
        model=tk.StringVar()
        slots.append((enabled,critique,role,provider,model))
        for col,widget in enumerate((
            ttk.Checkbutton(table,variable=enabled),
            ttk.Checkbutton(table,variable=critique),
            ttk.Entry(table,textvariable=role),
            ttk.Combobox(table,textvariable=provider,values=PROVIDERS,state="readonly",width=14),
            ttk.Entry(table,textvariable=model))):
            widget.grid(row=i+1,column=col,sticky="ew",padx=3,pady=2)
    ttk.Label(table,text="Unchecked blank-model rows are omitted; configured unchecked rows remain disabled.",wraplength=700).grid(row=9,column=0,columnspan=5,sticky="w",pady=(4,0))
    moderator=ttk.LabelFrame(setup,text="Moderator (required)",padding=7)
    moderator.grid(row=1,column=0,sticky="ew",pady=(0,8))
    moderator.columnconfigure(0,weight=1);moderator.columnconfigure(2,weight=1)
    mod_role=tk.StringVar(value="Moderator");mod_provider=tk.StringVar(value="openai");mod_model=tk.StringVar()
    for col,(label,widget) in enumerate((
        ("Role label",ttk.Entry(moderator,textvariable=mod_role)),
        ("Provider",ttk.Combobox(moderator,textvariable=mod_provider,values=PROVIDERS,state="readonly",width=14)),
        ("Exact model ID",ttk.Entry(moderator,textvariable=mod_model)))):
        ttk.Label(moderator,text=label).grid(row=0,column=col,sticky="w",padx=3)
        widget.grid(row=1,column=col,sticky="ew",padx=3)

    budget=ttk.LabelFrame(setup,text="Request ceilings",padding=7)
    budget.grid(row=2,column=0,sticky="ew",pady=(0,8))
    mode=tk.StringVar(value="debate");rounds=tk.StringVar(value="1");tokens=tk.StringVar(value="512");calls=tk.StringVar(value="17")
    for col,(label,widget) in enumerate((
        ("Mode",ttk.Combobox(budget,values=tuple(council.MODES),textvariable=mode,state="readonly",width=14)),
        ("Rounds (0–2)",ttk.Spinbox(budget,textvariable=rounds,from_=0,to=2,width=10)),
        ("Output tokens/call (256–2048)",ttk.Spinbox(budget,textvariable=tokens,from_=256,to=2048,width=12)),
        ("Max requests (3–25)",ttk.Spinbox(budget,textvariable=calls,from_=3,to=25,width=12)))):
        ttk.Label(budget,text=label).grid(row=0,column=col,sticky="w",padx=6)
        widget.grid(row=1,column=col,sticky="ew",padx=6)
    key_frame=ttk.LabelFrame(setup,text="Provider API key slots · masked, memory only",padding=7)
    key_frame.grid(row=3,column=0,sticky="ew")
    key_frame.columnconfigure(1,weight=1)
    key_vars={}
    names={"openai":"OpenAI","anthropic":"Anthropic","gemini":"Gemini","xai":"xAI / Grok","deepseek":"DeepSeek"}
    for i,p in enumerate(PROVIDERS):
        key_vars[p]=tk.StringVar()
        ttk.Label(key_frame,text=names[p]).grid(row=i,column=0,sticky="w",padx=3,pady=2)
        ttk.Entry(key_frame,textvariable=key_vars[p],show="*").grid(row=i,column=1,sticky="ew",padx=3,pady=2)
    ttk.Label(key_frame,text="Enter keys only for enabled providers and the moderator. No environment, credential file or model list lookup.",wraplength=700).grid(row=5,column=0,columnspan=2,sticky="w")
    ttk.Button(setup,text="Continue to topic and review",command=lambda:(notebook.select(review),topic_widget.focus_set())).grid(row=4,column=0,sticky="e",pady=8)

    review.columnconfigure(0,weight=1);review.rowconfigure(3,weight=1)
    ttk.Label(review,text="Topic · public or otherwise shareable text only").grid(row=0,column=0,sticky="w")
    topic_widget=ScrolledText(review,height=5,wrap="word")
    topic_widget.grid(row=1,column=0,sticky="ew",pady=(3,8))
    preview_area=ScrolledText(review,height=16,state="disabled",wrap="word")
    preview_area.grid(row=3,column=0,sticky="nsew",pady=6)
    consent_topic=tk.BooleanVar();consent_share=tk.BooleanVar()
    ttk.Checkbutton(review,text="I confirm the exact topic is non-confidential.",variable=consent_topic).grid(row=4,column=0,sticky="w")
    ttk.Checkbutton(review,text="I approve named-provider sharing of the topic and peer excerpts, possible retention and charges.",variable=consent_share).grid(row=5,column=0,sticky="w")
    result_tab.columnconfigure(0,weight=1);result_tab.rowconfigure(0,weight=1)
    result_area=ScrolledText(result_tab,state="disabled",wrap="word")
    result_area.grid(row=0,column=0,sticky="nsew")
    ttk.Label(result_tab,text="Local report · save JSON for reuse or HTML for offline viewing. Review privacy before exporting.",wraplength=720).grid(row=1,column=0,sticky="w")
    status=tk.StringVar(value="Ready. Configure exact provider/model IDs; nothing is sent during preview.")
    ttk.Label(root,textvariable=status,padding=8,wraplength=950).grid(row=2,column=0,sticky="ew")
    gate=ReviewGate()
    current_report=None
    busy=False
    exporting=False
    done=queue.Queue()

    def set_text(widget,value):
        widget.configure(state="normal");widget.delete("1.0","end");widget.insert("1.0",value);widget.configure(state="disabled")

    def snapshot():
        people=[];challenge=[]
        for enabled,critique,role,provider,model in slots:
            if not enabled.get() and not model.get().strip(): continue
            p={"role":role.get().strip(),"provider":provider.get(),"model":model.get().strip(),"enabled":bool(enabled.get())}
            people.append(p)
            if enabled.get() and critique.get(): challenge.append(p["role"])
        def number(var,name):
            value=var.get()
            if not value.isascii() or not value.isdecimal() or len(value)>5:
                raise ValueError(name+": enter a whole number.")
            return int(value)
        raw={"participants":people,"moderator":{"role":mod_role.get().strip(),"provider":mod_provider.get(),"model":mod_model.get().strip()},
             "challenge_roles":challenge,"mode":mode.get(),"rounds":number(rounds,"Challenge rounds"),
             "max_output_tokens":number(tokens,"Output token ceiling"),"max_calls":number(calls,"Maximum requests")}
        return raw,topic_widget.get("1.0","end-1c").strip()

    def refresh_run_button(*_args):
        try:
            raw,topic=snapshot()
            ready=not busy and not exporting and not gate.confirming and gate.ready(raw,topic,consent_topic.get(),consent_share.get())
        except (ValueError,TypeError):
            ready=False
        run_button.configure(state="normal" if ready else "disabled")

    def invalidate_review(*_args):
        if busy:return
        had_preview=gate.pending is not None
        gate.invalidate();consent_topic.set(False);consent_share.set(False)
        if had_preview:
            set_text(preview_area,"Panel, key slots or topic changed. Create a new offline preview and approve it. No requests were made.")
            status.set("Review changed · create a fresh preview.")
        refresh_run_button()

    def topic_changed(_event):
        if topic_widget.edit_modified():
            topic_widget.edit_modified(False)
            invalidate_review()

    def preview():
        if busy or exporting or gate.confirming:return
        invalidate_review()
        try:
            raw,topic=snapshot()
            preflight_panel(raw,topic,{p:v.get() for p,v in key_vars.items()})
            value=preview_panel(raw,topic)
        except (ValueError,TypeError) as error:
            set_text(preview_area,"Offline preview refused: "+(str(error) if type(error) is ValueError else "Invalid field.")+" Correct the topic or use Edit setup. Your other entered keys have not changed. No requests were made.")
            status.set("Preview refused; correct the indicated field and preview again. No requests sent.")
            preview_area.focus_set()
            return
        set_text(preview_area,value);gate.remember(raw,topic)
        preview_area.focus_set()
        status.set("Offline preview ready; read it and explicitly approve both statements.")
        refresh_run_button()

    review_actions=ttk.Frame(review)
    review_actions.grid(row=2,column=0,sticky="ew")
    ttk.Button(review_actions,text="Edit setup",command=lambda:notebook.select(setup_page)).pack(side="left",padx=(0,8))
    ttk.Button(review_actions,text="Preview exact panel and request ceilings",command=preview).pack(side="left")

    def clear_keys():
        for var in key_vars.values(): var.set("")

    def poll():
        nonlocal busy,current_report
        try: successful,report,current_report=done.get_nowait()
        except queue.Empty:
            root.after(100,poll);return
        busy=False;gate.invalidate();clear_keys();consent_share.set(False);consent_topic.set(False)
        refresh_run_button()
        for button in export_buttons:
            button.configure(state="normal" if successful and current_report is not None else "disabled")
        set_text(result_area,report)
        notebook.select(result_tab)
        status.set("Panel returned; inspect actual coverage. Key slots cleared." if successful else "Panel failed or was refused; inspect limitations. Key slots cleared.")

    def execute():
        nonlocal busy,current_report
        if gate.confirming:
            gate.invalidate();refresh_run_button()
            return
        if busy or exporting:return
        def confirm_run():
            refresh_run_button()
            return messagebox.askyesno("Start external model panel?","Start exactly the approved panel once? Named providers may receive the topic and peer excerpts, and may charge for usage.",parent=root)
        try:
            approved=gate.authorize(snapshot,lambda:{p:v.get() for p,v in key_vars.items()},
                                   lambda:(consent_topic.get(),consent_share.get()),confirm_run)
        except (ValueError,TypeError) as error:
            invalidate_review()
            set_text(preview_area,"Confirmation refused. Create a fresh preview before running.")
            messagebox.showwarning("Offline preflight", (str(error) if type(error) is ValueError else "Invalid field.")+" No requests were made. Key slots remain unchanged.",parent=root)
            return
        finally:
            refresh_run_button()
        if approved is None:return
        raw,topic,keys=approved
        busy=True;clear_keys();current_report=None;run_button.configure(state="disabled")
        for button in export_buttons: button.configure(state="disabled")
        set_text(result_area,"Running one explicitly approved panel. No automatic retry. Wait for recorded results.")
        notebook.select(result_tab);status.set("Panel running; key slots cleared. This window cannot start a second run.")
        def worker():
            try:
                report,data=run_panel_result(raw,topic,keys,confirmed=True)
                done.put((True,report,data))
            except Exception:
                done.put((False,"Panel unavailable or refused. Check required credentials, exact model IDs and limits. No automatic retry; any completed provider requests may have incurred charges.",None))
            finally:
                keys.clear()
        threading.Thread(target=worker,daemon=False).start()
        root.after(100,poll)

    def save_report(suffix):
        nonlocal exporting
        if current_report is None or busy or exporting or gate.confirming: return
        exporting=True
        report=current_report
        refresh_run_button()
        for button in export_buttons: button.configure(state="disabled")
        try:
            format_name=suffix[1:].upper()
            if not messagebox.askyesno("Private report export",f"Save a new private {format_name} report outside Git checkouts and shared folders? Redacted results may still contain confidential content. No provider requests are made.",parent=root):
                return
            target=filedialog.asksaveasfilename(parent=root,title=f"Choose a new private {format_name} report",defaultextension=suffix,filetypes=[(f"{format_name} report","*"+suffix)])
            if not target:return
            if Path(target).suffix.lower()!=suffix:
                raise ValueError(f"Choose a new {format_name} filename ending in {suffix}.")
            export_report(report,target)
            status.set(f"Private {format_name} report saved locally. No new provider requests made.")
        except (ValueError,OSError,RecursionError,UnicodeError) as error:
            messagebox.showwarning("Export refused",str(error) if type(error) is ValueError else "Choose a new writable private path; existing files are not overwritten.",parent=root)
        finally:
            exporting=False
            refresh_run_button()
            for button in export_buttons:
                button.configure(state="normal" if current_report is not None and not busy else "disabled")
    export_actions=ttk.Frame(result_tab)
    export_actions.grid(row=2,column=0,sticky="e",pady=6)
    export_buttons=[]
    for suffix,label in ((".json","Save private JSON…"),(".html","Save private HTML…")):
        button=ttk.Button(export_actions,text=label,command=lambda suffix=suffix:save_report(suffix),state="disabled")
        button.pack(side="left",padx=(8,0));export_buttons.append(button)
    run_button=ttk.Button(review,text="Run approved panel once",command=execute,state="disabled")
    run_button.grid(row=6,column=0,sticky="e",pady=6)
    # Edits invalidate the review even if subsequently changed back. The Run
    # button reflects readiness; execute() still repeats all authorization checks.
    for var in [v for slot in slots for v in slot]+[mod_role,mod_provider,mod_model,mode,rounds,tokens,calls]+list(key_vars.values()):
        var.trace_add("write",invalidate_review)
    def consent_changed(*_args):
        if gate.confirming: gate.invalidate()
        refresh_run_button()
    for var in (consent_topic,consent_share): var.trace_add("write",consent_changed)
    topic_widget.bind("<<Modified>>",topic_changed)
    topic_widget.edit_modified(False)
    def close():
        if gate.confirming or exporting:
            status.set("Finish or cancel the active dialog before closing.")
            return
        if busy:
            messagebox.showinfo("Panel running","Wait for the current requests to finish. Closing does not silently cancel provider calls.",parent=root)
            return
        clear_keys();root.destroy()
    root.protocol("WM_DELETE_WINDOW",close)
    root.mainloop()
    return 0


if __name__=="__main__":
    sys.exit(launch())
