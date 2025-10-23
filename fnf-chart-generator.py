#!/usr/bin/env python3
"""
FNF Chart Generator 1.0.0
Full integrated version with V-Slice, P-Slice, Psych Engine
- Options with defaults
- Validation
- Dynamic show/hide option frames
- Proper export filenames and metadata
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import json, os

# ---------------- Helpers ----------------

def safe_name(s):
    s = (s or "").strip()
    return "".join(c if c.isalnum() or c in "-_" else "-" for c in s.replace(" ", "-"))

def write_json(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
    return path

def parse_comma_list(s):
    return [x.strip() for x in (s or "").split(",") if x.strip()]

def parse_int_list(s, count=None, clamp=None):
    lst = []
    items = parse_comma_list(s)
    for i in range(count or len(items)):
        try: n = int(items[i]) if i < len(items) else 0
        except: n = 0
        if clamp:
            n = max(clamp[0], min(clamp[1], n))
        lst.append(n)
    return lst

# ---------------- Exporters ----------------

def export_psych(data, notes, out_folder):
    diffs = parse_comma_list(data.get("Difficulty (comma-separated):"))
    exported = []
    for diff in diffs:
        payload = {
            "player2": data.get("Player 2 Character:", "dad"),
            "player1": data.get("Player 1 Character:", "bf"),
            "offset": int(data.get("Offset (ms):",0)),
            "notes":[{"sectionNotes":[[[0,0,0]]],"sectionBeats":4,"mustHitSection":False}],
            "events": [],
            "gfVersion": data.get("GF Version:", "gf"),
            "charter": data.get("Charter:", "Unknown"),
            "needsVoices": True,
            "song": data.get("Song Name:", "Song"),
            "generatedBy": "FNF Chart Generator 1.0.0",
            "format": "FNF Chart Generator 1.0.0",
            "stage": data.get("Stage:", "stage"),
            "bpm": int(float(data.get("BPM:", 120))),
            "artist": data.get("Artist:", "Unknown"),
            "speed": float(data.get("Chart Speed:", 1.0))
        }
        fname = f"{safe_name(data.get('Song Name:'))}-{safe_name(diff)}.json"
        exported.append(write_json(os.path.join(out_folder,fname), payload))
    return exported

def export_pslice(data, notes, out_folder):
    diffs = parse_comma_list(data.get("Difficulty (comma-separated):"))
    exported = []
    for diff in diffs:
        payload = {
            "player2": data.get("Player 2 Character:", "dad"),
            "player1": data.get("Player 1 Character:", "bf"),
            "offset": int(data.get("Offset (ms):",0)),
            "notes":[{"sectionNotes":[[[0,0,0]]],"sectionBeats":4,"mustHitSection":False}],
            "events": [],
            "gfVersion": data.get("GF Version:", "gf"),
            "charter": data.get("Charter:", "Unknown"),
            "needsVoices": True,
            "song": data.get("Song Name:", "Song"),
            "generatedBy": "FNF Chart Generator 1.0.0",
            "format": "FNF Chart Generator 1.0.0",
            "stage": data.get("Stage:", "stage"),
            "bpm": int(float(data.get("BPM:", 120))),
            "artist": data.get("Artist:", "Unknown"),
            "speed": float(data.get("Chart Speed:", 1.0))
        }
        fname = f"{safe_name(data.get('Song Name:'))}-{safe_name(diff)}.json"
        exported.append(write_json(os.path.join(out_folder,fname), payload))
    # metadata.json
    meta = {
        "songRating": int(data.get("Song Rating",0)),
        "albumId": data.get("Album ID","volume1"),
        "freeplayCharacter": data.get("Freeplay Character","bf"),
        "freeplayWeekName": data.get("Freeplay Week Name","week 1"),
        "freeplaySongLength": int(data.get("Freeplay Song Length",0)),
        "altInstrumentalSongs": data.get("Alt Instrumental Songs","Bopeebo (Pico Mix)"),
        "allowErectVariants": True,
        "freeplayPrevStart":0,
        "freeplayPrevEnd":0
    }
    exported.append(write_json(os.path.join(out_folder,"metadata.json"), meta))
    return exported

def export_vslice(data, notes, out_folder):
    variant = data.get("Variant:")
    chart_fname = f"{safe_name(data.get('Song Name:','Song'))}-chart"
    meta_fname = f"{safe_name(data.get('Song Name:','Song'))}-metadata"
    if variant:
        chart_fname += f"-{safe_name(variant)}"
        meta_fname += f"-{safe_name(variant)}"
    chart_fname += ".json"; meta_fname += ".json"
    diffs = parse_comma_list(data.get("V-Slice Difficulties")) or ["diff1","diff2","diff3"]
    scroll_speeds = parse_int_list(data.get("Scroll Speeds","2,2,2"), count=len(diffs))
    ratings = parse_int_list(data.get("Ratings","1,1,2"), count=len(diffs), clamp=(0,15))
    chart = {
        "version":"2.0.0",
        "scrollSpeed":{diff: scroll_speeds[i] for i,diff in enumerate(diffs)},
        "events":[],
        "notes": {diff:[{"t":0,"d":"0-0","l":0,"k":"note","p":[]} for n in notes] for diff in diffs},
        "generatedBy":"FNF Chart Generator 1.0.0"
    }
    write_json(os.path.join(out_folder, chart_fname), chart)
    meta = {
        "version":"1.0.0",
        "timeFormat":"ms",
        "artist":data.get("Artist:","Unknown"),
        "charter":data.get("Charter:","Unknown"),
        "playData":{
            "stage":data.get("Stage:","stage"),
            "characters":{
                "player":data.get("Player 1 Character:","bf"),
                "girlfriend":data.get("GF Version:","gf"),
                "opponent":data.get("Player 2 Character:","dad")
            },
            "ratings":{diff:ratings[i] for i,diff in enumerate(diffs)},
            "difficulties":diffs,
            "noteStyle":data.get("Note Style","funkin"),
            "album":data.get("Album ID","volume1"),
            "stickerPack":data.get("StickerPack","bf-standard"),
            "previewStart":int(data.get("Preview Start",0)),
            "previewEnd":int(data.get("Preview End",15000))
        },
        "songName":data.get("Song Name:","Song"),
        "timeChanges":[],
        "generatedBy":"FNF Chart Generator 1.0.0"
    }
    write_json(os.path.join(out_folder, meta_fname), meta)
    return [os.path.join(out_folder, chart_fname), os.path.join(out_folder, meta_fname)]

# ---------------- GUI ----------------

class ScrollableFrame(ttk.Frame):
    def __init__(self, container, *args, **kwargs):
        super().__init__(container, *args, **kwargs)
        canvas = tk.Canvas(self, borderwidth=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        self.scrollable_frame = ttk.Frame(canvas)
        self.scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0,0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)),"units"))

class ChartGeneratorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("FNF Chart Generator 1.0.0")
        self.geometry("800x900")
        container = ScrollableFrame(self)
        container.pack(fill="both", expand=True)
        self.frm = container.scrollable_frame
        self.notes = []
        self.create_widgets()

    def create_widgets(self):
        frm = self.frm
        ttk.Label(frm,text="FNF Chart Generator 1.0.0", font=("Helvetica",16,"bold")).pack(pady=(0,12))
        form = ttk.Frame(frm); form.pack(pady=6,fill="x")
        self.fields={}
        def add_field(label, default=""):
            row = ttk.Frame(form); row.pack(fill="x",pady=2)
            ttk.Label(row,text=label,width=28,anchor="w").pack(side="left")
            e = ttk.Entry(row,width=36); e.pack(side="left",padx=6); e.insert(0,default)
            self.fields[label]=e
        # Common fields
        add_field("BPM:", "180")
        add_field("Song Name:", "")
        add_field("Player 1 Character:", "bf")
        add_field("Player 2 Character:", "dad")
        add_field("Chart Speed:", "2.6")
        add_field("Default Sustain Length (ms):", "0")
        add_field("Offset (ms):", "0")
        add_field("GF Version:", "gf")
        add_field("Charter:", "Unknown Charter")
        add_field("Game Over Character:", "bf-dead")
        add_field("Artist:", "Unknown Artist")
        add_field("Stage:", "stage")
        add_field("Variant:", "")
        add_field("Difficulty (comma-separated):", "diff1,diff2,diff3")

        # V-Slice Options
        self.v_frame = ttk.LabelFrame(frm,text="V-Slice Options"); self.v_frame.pack(fill="x",pady=6)
        v_opts = [
            ("V-Slice Difficulties","diff1,diff2,diff3"),
            ("Scroll Speeds","2,2,2"),
            ("Player","bf"),
            ("Girlfriend","gf"),
            ("Opponent","dad"),
            ("Album ID","volume1"),
            ("Note Style","funkin"),
            ("StickerPack","bf-standard"),
            ("Ratings","1,1,2"),
            ("Preview Start","0"),
            ("Preview End","15000")
        ]
        for label, default in v_opts:
            e = ttk.Entry(self.v_frame); e.pack(fill="x",padx=6,pady=2); e.insert(0,default)
            self.fields[label]=e

        # P-Slice Options
        self.p_frame = ttk.LabelFrame(frm,text="P-Slice Options"); self.p_frame.pack(fill="x",pady=6)
        p_opts=[
            ("Song Rating","0"),
            ("Album ID","volume1"),
            ("Freeplay Character","bf"),
            ("Freeplay Week Name","week 1"),
            ("Freeplay Song Length","0"),
            ("Alt Instrumental Songs","Bopeebo (Pico Mix)")
        ]
        for label, default in p_opts:
            e=ttk.Entry(self.p_frame); e.pack(fill="x",padx=6,pady=2); e.insert(0,default)
            self.fields[label]=e

        # Notes editor
        notes_frame = ttk.LabelFrame(frm,text="Notes (simple editor)"); notes_frame.pack(fill="x",pady=6)
        nf = ttk.Frame(notes_frame); nf.pack(fill="x",pady=4)
        ttk.Label(nf,text="Beat:").grid(row=0,column=0,sticky="w")
        self.beat_entry = ttk.Entry(nf,width=8); self.beat_entry.grid(row=0,column=1,padx=4)
        ttk.Label(nf,text="Lane (0-3):").grid(row=0,column=2,sticky="w")
        self.lane_entry = ttk.Entry(nf,width=6); self.lane_entry.grid(row=0,column=3,padx=4)
        ttk.Label(nf,text="Length (beats):").grid(row=0,column=4,sticky="w")
        self.len_entry = ttk.Entry(nf,width=6); self.len_entry.grid(row=0,column=5,padx=4)
        ttk.Button(nf,text="Add Note",command=self.add_note).grid(row=0,column=6,padx=6)
        ttk.Button(nf,text="Clear Notes",command=self.clear_notes).grid(row=0,column=7,padx=6)
        self.notes_listbox = tk.Listbox(notes_frame,height=6); self.notes_listbox.pack(fill="both",padx=6,pady=4)

        # Output folder
        outf = ttk.Frame(frm); outf.pack(fill="x",pady=6)
        ttk.Label(outf,text="Output folder:").pack(side="left")
        self.output_folder_var = tk.StringVar(value=os.getcwd())
        ttk.Entry(outf,textvariable=self.output_folder_var,width=48).pack(side="left",padx=6)
        ttk.Button(outf,text="Browse...",command=self.browse_output).pack(side="left")

        # Export checkboxes
        formats_frame = ttk.LabelFrame(frm,text="Export Formats"); formats_frame.pack(fill="x",pady=6)
        self.export_psych = tk.BooleanVar(value=True)
        self.export_vslice = tk.BooleanVar(value=False)
        self.export_pslice = tk.BooleanVar(value=False)
        ttk.Checkbutton(formats_frame,text="Psych Engine (.json)",variable=self.export_psych).pack(anchor="w",padx=8,pady=2)
        ttk.Checkbutton(formats_frame,text="V-Slice (.json)",variable=self.export_vslice).pack(anchor="w",padx=8,pady=2)
        ttk.Checkbutton(formats_frame,text="P-Slice (.json)",variable=self.export_pslice).pack(anchor="w",padx=8,pady=2)

        # Show/hide option frames
        def toggle_frames(*args):
            self.v_frame.pack_forget(); self.p_frame.pack_forget()
            if self.export_vslice.get(): self.v_frame.pack(fill="x",pady=6)
            if self.export_pslice.get(): self.p_frame.pack(fill="x",pady=6)
        self.export_vslice.trace_add("write", toggle_frames)
        self.export_pslice.trace_add("write", toggle_frames)
        toggle_frames()

        # Status + generate
        self.status_label = ttk.Label(frm,text="Ready to generate",anchor="center")
        self.status_label.pack(fill="x",pady=(12,6))
        ttk.Button(frm,text="Generate Chart Files",command=self.generate).pack(pady=(6,12))

    # --------- Notes functions ---------
    def add_note(self):
        try:
            beat = float(self.beat_entry.get())
            lane = int(self.lane_entry.get())
            length = float(self.len_entry.get()) if self.len_entry.get() else 0
            if lane<0 or lane>3: raise ValueError("Lane must be 0-3")
        except Exception as e:
            messagebox.showerror("Invalid note",f"Failed to add note: {e}"); return
        note = {"beat":beat,"lane":lane,"length":length}
        self.notes.append(note)
        self.notes_listbox.insert("end",f"Beat {beat}  Lane {lane}  Len {length}")

    def clear_notes(self): self.notes=[]; self.notes_listbox.delete(0,"end")
    def browse_output(self):
        p = filedialog.askdirectory(initialdir=self.output_folder_var.get())
        if p: self.output_folder_var.set(p)
    def gather_fields(self): return {k:e.get() for k,e in self.fields.items()}

    # --------- Generate function ---------
    def generate(self):
        data = self.gather_fields()
        out_folder = self.output_folder_var.get() or os.getcwd()
        os.makedirs(out_folder, exist_ok=True)
        exported=[]
        try:
            if self.export_psych.get(): exported+=export_psych(data,self.notes,out_folder)
            if self.export_vslice.get(): exported+=export_vslice(data,self.notes,out_folder)
            if self.export_pslice.get(): exported+=export_pslice(data,self.notes,out_folder)
        except Exception as e:
            messagebox.showerror("Export error",f"An error occurred while exporting: {e}"); return
        if not exported: messagebox.showwarning("No format selected","Please select at least one export format."); return
        self.status_label.config(text=f"Exported {len(exported)} file(s) to {out_folder}")
        messagebox.showinfo("Export complete","Exported files:\n"+"\n".join(exported))

if __name__=="__main__":
    app = ChartGeneratorApp()
    app.mainloop()
