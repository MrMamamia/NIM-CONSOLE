"""Chat-style NVIDIA NIM client. Run: python nim_console.py (standard library only)."""
import base64, json, mimetypes, os, queue, threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from urllib.request import Request, urlopen
from urllib.error import HTTPError

ROOT = "https://integrate.api.nvidia.com/v1"
DEFAULT = "meta/llama-3.1-8b-instruct"
TEXT = {".txt", ".md", ".csv", ".json", ".py", ".js", ".ts", ".html", ".css", ".xml", ".yaml", ".yml", ".toml", ".log", ".sql", ".java", ".c", ".cpp", ".h", ".rs", ".go", ".sh"}

class App(tk.Tk):
 def __init__(self):
  super().__init__(); self.title("NIM Chat"); self.geometry("1100x760"); self.minsize(760,560)
  self.hist=[]; self.file=None; self.q=queue.Queue(); self.configure(bg="#212121"); self.style(); self.ui(); self.after(70,self.poll)
 def style(self):
  s=ttk.Style(self); s.theme_use("clam"); s.configure("TFrame",background="#212121"); s.configure("Side.TFrame",background="#171717"); s.configure("Panel.TFrame",background="#2d2d2d"); s.configure("TLabel",background="#212121",foreground="#ececec",font=("Segoe UI",10)); s.configure("Side.TLabel",background="#171717",foreground="#ececec",font=("Segoe UI",10)); s.configure("Muted.TLabel",background="#171717",foreground="#999999",font=("Segoe UI",9)); s.configure("TEntry",fieldbackground="#404040",foreground="#fff",insertcolor="#fff",bordercolor="#555"); s.configure("TCombobox",fieldbackground="#404040",background="#404040",foreground="#fff",arrowcolor="#ddd"); s.map("TCombobox",fieldbackground=[("readonly","#404040")],foreground=[("readonly","#fff")]); s.configure("TButton",background="#3a3a3a",foreground="#f5f5f5",padding=(9,6),borderwidth=0); s.map("TButton",background=[("active","#505050")]); s.configure("Send.TButton",background="#fff",foreground="#161616",font=("Segoe UI Semibold",10),padding=(13,8))
 def ui(self):
  shell=ttk.Frame(self); shell.pack(fill="both",expand=True)
  side=ttk.Frame(shell,style="Side.TFrame",width=270,padding=16); side.pack(side="left",fill="y"); side.pack_propagate(False)
  ttk.Label(side,text="NIM Chat",style="Side.TLabel",font=("Segoe UI Semibold",17)).pack(anchor="w"); ttk.Label(side,text="NVIDIA NIM API client",style="Muted.TLabel").pack(anchor="w",pady=(1,22)); ttk.Button(side,text="＋  New chat",command=self.new).pack(fill="x"); ttk.Separator(side).pack(fill="x",pady=18)
  ttk.Label(side,text="CONNECTION",style="Muted.TLabel").pack(anchor="w"); ttk.Label(side,text="NVIDIA API key",style="Side.TLabel").pack(anchor="w",pady=(8,0)); self.key=ttk.Entry(side,show="•"); self.key.insert(0,os.getenv("NVIDIA_API_KEY","")); self.key.pack(fill="x",pady=(4,12)); ttk.Label(side,text="Model",style="Side.TLabel").pack(anchor="w"); self.model=ttk.Combobox(side,values=[DEFAULT],state="normal"); self.model.set(DEFAULT); self.model.pack(fill="x",pady=(4,6)); self.reload=ttk.Button(side,text="↻  Refresh available models",command=self.models); self.reload.pack(fill="x"); ttk.Label(side,text="Uses your key to call /v1/models.",style="Muted.TLabel",wraplength=225).pack(anchor="w",pady=6)
  ttk.Separator(side).pack(fill="x",pady=16); ttk.Label(side,text="RESPONSE SETTINGS",style="Muted.TLabel").pack(anchor="w"); ttk.Label(side,text="Temperature",style="Side.TLabel").pack(anchor="w",pady=(8,0)); self.temp=tk.DoubleVar(value=.7); ttk.Scale(side,from_=0,to=1,variable=self.temp,length=220).pack(anchor="w",pady=(3,0)); self.tlabel=ttk.Label(side,text="0.70",style="Muted.TLabel"); self.tlabel.pack(anchor="w"); self.temp.trace_add("write",lambda *_:self.tlabel.config(text=f"{self.temp.get():.2f}")); ttk.Label(side,text="Max tokens",style="Side.TLabel").pack(anchor="w",pady=(10,0)); self.max=ttk.Entry(side); self.max.insert(0,"1024"); self.max.pack(fill="x",pady=(4,0)); ttk.Label(side,text="Key stays in memory only.",style="Muted.TLabel").pack(side="bottom",anchor="w")
  main=ttk.Frame(shell); main.pack(side="left",fill="both",expand=True); head=ttk.Frame(main,padding=(26,18,26,12)); head.pack(fill="x"); ttk.Label(head,text="New conversation",font=("Segoe UI Semibold",16)).pack(side="left"); self.status=ttk.Label(head,text="Ready",foreground="#999"); self.status.pack(side="right")
  self.chat=tk.Text(main,bg="#212121",fg="#eee",relief="flat",wrap="word",state="disabled",padx=40,pady=10,font=("Segoe UI",11),spacing1=5,spacing3=5); self.chat.pack(fill="both",expand=True); self.chat.tag_configure("you",foreground="#fff",background="#303030",lmargin1=170,lmargin2=170,rmargin=25,spacing1=18,spacing3=18); self.chat.tag_configure("nim",foreground="#eee",lmargin1=28,lmargin2=28,rmargin=120,spacing1=18,spacing3=18); self.chat.tag_configure("label",foreground="#999",font=("Segoe UI Semibold",9)); self.chat.tag_configure("note",foreground="#999",justify="center",spacing1=18,spacing3=10); self.note("Ask anything — NIM responds with the selected model.")
  box=ttk.Frame(main,style="Panel.TFrame",padding=(20,14)); box.pack(side="bottom",fill="x"); self.chat.pack_forget(); self.chat.pack(fill="both",expand=True); self.flabel=ttk.Label(box,text="",background="#2d2d2d",foreground="#ccc"); self.flabel.pack(anchor="w",padx=4); row=ttk.Frame(box,style="Panel.TFrame"); row.pack(fill="x"); ttk.Button(row,text="＋",width=3,command=self.pick).pack(side="left",padx=(0,8)); self.input=tk.Text(row,height=3,bg="#404040",fg="#fff",insertbackground="#fff",relief="flat",wrap="word",font=("Segoe UI",11),padx=12,pady=8); self.input.pack(side="left",fill="both",expand=True); self.send=ttk.Button(row,text="Send  ↑",style="Send.TButton",command=self.ask); self.send.pack(side="left",padx=(9,0),pady=4); self.bind("<Control-Return>",lambda _:self.ask())
 def note(self,x): self.chat.config(state="normal"); self.chat.insert("end",x+"\n","note"); self.chat.config(state="disabled")
 def write(self,label,x,tag): self.chat.config(state="normal"); self.chat.insert("end",label+"\n","label"); self.chat.insert("end",x+"\n",tag); self.chat.config(state="disabled"); self.chat.see("end")
 def new(self): self.hist=[]; self.file=None; self.flabel.config(text=""); self.chat.config(state="normal"); self.chat.delete("1.0","end"); self.chat.config(state="disabled"); self.note("New conversation started."); self.status.config(text="Ready")
 def pick(self):
  p=filedialog.askopenfilename(title="Attach a text file or image")
  if not p:return
  f=Path(p)
  if f.stat().st_size>180000: messagebox.showwarning("File too large","This client supports files up to 180 KB. Larger media needs NVIDIA NVCF Asset APIs."); return
  if f.suffix.lower() in TEXT:
   try:self.file=("text",f.name,f.read_text(encoding="utf-8"))
   except UnicodeDecodeError: messagebox.showwarning("Unsupported encoding","Please choose a UTF-8 text file."); return
  else:
   m=mimetypes.guess_type(p)[0]
   if m not in {"image/png","image/jpeg","image/webp","image/gif"}: messagebox.showwarning("Unsupported file","Attach text/code or PNG, JPEG, WEBP, GIF images."); return
   self.file=("image",f.name,"data:"+m+";base64,"+base64.b64encode(f.read_bytes()).decode())
  self.flabel.config(text="Attached: "+f.name+"   ×",cursor="hand2"); self.flabel.bind("<Button-1>",lambda _:self.clear())
 def clear(self): self.file=None; self.flabel.config(text="")
 def ask(self):
  key,x=self.key.get().strip(),self.input.get("1.0","end").strip()
  if not key: messagebox.showwarning("API key needed","Enter your NVIDIA API key in the sidebar."); return
  if not x and not self.file:return
  try: maximum=int(self.max.get())
  except ValueError: messagebox.showwarning("Invalid setting","Max tokens must be a whole number."); return
  content=x; shown=x
  if self.file:
   typ,name,data=self.file; shown=(shown+"\n\n" if shown else "")+"[Attached: "+name+"]"
   if typ=="text": content=(content+"\n\n" if content else "")+f"<file name=\"{name}\">\n{data}\n</file>"
   else: content=[{"type":"text","text":content or f"Please examine this image ({name})."},{"type":"image_url","image_url":{"url":data}}]
  self.write("YOU",shown,"you"); self.hist.append({"role":"user","content":content}); self.input.delete("1.0","end"); self.clear(); self.send.state(["disabled"]); self.status.config(text="NIM is thinking…"); pay={"model":self.model.get().strip(),"messages":self.hist,"temperature":round(self.temp.get(),2),"max_tokens":maximum}; threading.Thread(target=self.post,args=(ROOT+"/chat/completions",key,pay,"chat"),daemon=True).start()
 def models(self):
  if not self.key.get().strip():messagebox.showwarning("API key needed","Enter your NVIDIA API key first."); return
  self.reload.state(["disabled"]); self.status.config(text="Loading models…"); threading.Thread(target=self.getmodels,args=(self.key.get().strip(),),daemon=True).start()
 def post(self,url,key,pay,event):
  try:
   req=Request(url,data=json.dumps(pay).encode(),headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"},method="POST")
   with urlopen(req,timeout=90) as r:d=json.loads(r.read().decode())
   self.q.put((event,d.get("choices",[{}])[0].get("message",{}).get("content","(No text returned.)"),False))
  except HTTPError as e:self.q.put((event,f"HTTP {e.code}\n\n"+e.read().decode(errors="replace"),True))
  except Exception as e:self.q.put((event,"Request failed\n\n"+str(e),True))
 def getmodels(self,key):
  try:
   with urlopen(Request(ROOT+"/models",headers={"Authorization":"Bearer "+key}),timeout=30) as r:d=json.loads(r.read().decode())
   self.q.put(("models",sorted(x["id"] for x in d.get("data",[]) if x.get("id")),False))
  except Exception as e:self.q.put(("models","Could not load models: "+str(e),True))
 def poll(self):
  try:
   event,data,error=self.q.get_nowait()
   if event=="models":
    self.reload.state(["!disabled"])
    if error:self.status.config(text=data)
    else:
     cur=self.model.get(); self.model["values"]=data
     if cur in data:self.model.set(cur)
     elif data:self.model.set(data[0])
     self.status.config(text=f"Loaded {len(data)} models.")
   else:
    self.write("ERROR" if error else "NIM",data,"nim")
    if not error:self.hist.append({"role":"assistant","content":data})
    self.send.state(["!disabled"]); self.status.config(text="Ready" if not error else "Request failed")
  except queue.Empty:pass
  self.after(70,self.poll)
if __name__=="__main__":App().mainloop()
