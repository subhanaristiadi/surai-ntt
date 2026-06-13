import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { toast } from "sonner";
import { Download, Loader2, LogOut, Pencil, Plus, RefreshCw, ShieldCheck, Trash2 } from "lucide-react";
import { Button } from "../components/ui/button";
import { Input } from "../components/ui/input";
import { Textarea } from "../components/ui/textarea";
import { Label } from "../components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "../components/ui/select";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "../components/ui/table";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "../components/ui/tabs";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogFooter,
} from "../components/ui/dialog";
import {
  API,
  createQuestion,
  deleteQuestion,
  deleteResponse,
  exportCsvUrl,
  fetchQuestions,
  fetchResponses,
  reseedQuestions,
  updateQuestion,
} from "../lib/api";
import { useAuth } from "../contexts/AuthContext";

const INPUT_TYPES = ["text", "textarea", "radio", "checkbox", "select", "number"];

export default function AdminPanel() {
  const [tab, setTab] = useState("pertanyaan");
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate("/");
  };

  return (
    <div className="py-12" data-testid="admin-page">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div>
            <div className="text-xs uppercase tracking-[0.2em] text-secondary font-semibold inline-flex items-center gap-1.5">
              <ShieldCheck size={14} /> Admin Panel
            </div>
            <h1 className="font-display font-bold text-3xl sm:text-4xl mt-2 tracking-tight">
              Kelola SURAI-NTT
            </h1>
            <p className="text-muted-foreground mt-2 text-sm">
              Masuk sebagai{" "}
              <span className="font-semibold text-foreground" data-testid="admin-current-email">
                {user?.email}
              </span>
              . CRUD pertanyaan survei, lihat & ekspor respons.
            </p>
          </div>
          <div className="flex gap-2 flex-wrap">
            <Button variant="outline" asChild data-testid="download-policy-brief-admin">
              <a href={`${API}/policy-brief/pdf`} target="_blank" rel="noreferrer">
                <Download size={16} className="mr-1.5" /> Policy Brief PDF
              </a>
            </Button>
            <Button variant="outline" asChild data-testid="export-umum-btn">
              <a href={exportCsvUrl("umum")} target="_blank" rel="noreferrer">
                <Download size={16} className="mr-1.5" /> Export CSV Umum
              </a>
            </Button>
            <Button variant="outline" asChild data-testid="export-umkm-btn">
              <a href={exportCsvUrl("umkm")} target="_blank" rel="noreferrer">
                <Download size={16} className="mr-1.5" /> Export CSV UMKM
              </a>
            </Button>
            <Button
              variant="ghost"
              className="text-destructive hover:text-destructive"
              onClick={handleLogout}
              data-testid="admin-logout-btn"
            >
              <LogOut size={16} className="mr-1.5" /> Keluar
            </Button>
          </div>
        </div>

        <Tabs value={tab} onValueChange={setTab} className="mt-8">
          <TabsList>
            <TabsTrigger value="pertanyaan" data-testid="tab-pertanyaan">Pertanyaan</TabsTrigger>
            <TabsTrigger value="responden" data-testid="tab-responden">Responden</TabsTrigger>
          </TabsList>
          <TabsContent value="pertanyaan" className="mt-6">
            <QuestionsManager />
          </TabsContent>
          <TabsContent value="responden" className="mt-6">
            <ResponsesManager />
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
}

function QuestionsManager() {
  const [type, setType] = useState("umum");
  const [questions, setQuestions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [editing, setEditing] = useState(null);
  const [adding, setAdding] = useState(false);

  const load = async () => {
    setLoading(true);
    try {
      const data = await fetchQuestions(type);
      setQuestions(data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [type]);

  const handleReseed = async () => {
    if (!window.confirm("Hapus semua pertanyaan dan kembalikan ke default? Tindakan ini tidak bisa dibatalkan.")) return;
    try {
      await reseedQuestions();
      toast.success("Pertanyaan default berhasil di-seed ulang");
      load();
    } catch {
      toast.error("Gagal seed ulang");
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm("Hapus pertanyaan ini?")) return;
    try {
      await deleteQuestion(id);
      toast.success("Pertanyaan dihapus");
      setQuestions((q) => q.filter((x) => x.id !== id));
    } catch {
      toast.error("Gagal menghapus");
    }
  };

  return (
    <div data-testid="questions-manager">
      <div className="flex flex-wrap items-center gap-3 mb-4">
        <Select value={type} onValueChange={setType}>
          <SelectTrigger className="w-48" data-testid="questions-type-select">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="umum">Survei Umum</SelectItem>
            <SelectItem value="umkm">Survei UMKM</SelectItem>
          </SelectContent>
        </Select>
        <Button onClick={() => setAdding(true)} data-testid="add-question-btn">
          <Plus size={16} className="mr-1.5" /> Tambah Pertanyaan
        </Button>
        <Button variant="outline" onClick={handleReseed} data-testid="reseed-btn">
          <RefreshCw size={16} className="mr-1.5" /> Reset ke Default
        </Button>
        <div className="ml-auto text-sm text-muted-foreground">
          Total: <span className="font-semibold text-foreground">{questions.length}</span> pertanyaan
        </div>
      </div>

      <div className="bg-white border border-border rounded-xl overflow-hidden">
        {loading ? (
          <div className="p-12 text-center"><Loader2 className="animate-spin mx-auto text-primary" /></div>
        ) : (
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead className="w-16">Step</TableHead>
                <TableHead>Label</TableHead>
                <TableHead className="w-28">Tipe</TableHead>
                <TableHead className="w-20">Wajib</TableHead>
                <TableHead className="w-32 text-right">Aksi</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {questions.map((q) => (
                <TableRow key={q.id} data-testid={`question-row-${q.key}`}>
                  <TableCell className="font-mono text-xs">{q.step}.{q.order}</TableCell>
                  <TableCell>
                    <div className="font-medium text-sm">{q.label}</div>
                    <div className="text-xs text-muted-foreground mt-0.5">{q.step_label} • key: {q.key}</div>
                  </TableCell>
                  <TableCell><span className="text-xs px-2 py-0.5 rounded bg-muted">{q.input_type}</span></TableCell>
                  <TableCell>{q.required ? "Ya" : "—"}</TableCell>
                  <TableCell className="text-right">
                    <Button size="sm" variant="ghost" onClick={() => setEditing(q)} data-testid={`edit-${q.key}`}><Pencil size={14} /></Button>
                    <Button size="sm" variant="ghost" className="text-destructive hover:text-destructive" onClick={() => handleDelete(q.id)} data-testid={`delete-${q.key}`}><Trash2 size={14} /></Button>
                  </TableCell>
                </TableRow>
              ))}
              {!questions.length && (
                <TableRow><TableCell colSpan={5} className="text-center text-muted-foreground py-8">Belum ada pertanyaan</TableCell></TableRow>
              )}
            </TableBody>
          </Table>
        )}
      </div>

      {(editing || adding) && (
        <QuestionDialog
          question={editing}
          surveyType={type}
          onClose={() => { setEditing(null); setAdding(false); }}
          onSaved={() => { setEditing(null); setAdding(false); load(); }}
        />
      )}
    </div>
  );
}

function QuestionDialog({ question, surveyType, onClose, onSaved }) {
  const [form, setForm] = useState(() => question ? { ...question, options: question.options || [] } : {
    survey_type: surveyType,
    step: 1,
    step_label: "",
    order: 0,
    key: "",
    label: "",
    input_type: "text",
    required: true,
    options: [],
  });
  const [saving, setSaving] = useState(false);
  const optionsText = (form.options || []).join("\n");

  const save = async () => {
    if (!form.label || !form.key) { toast.error("Label dan key wajib"); return; }
    setSaving(true);
    try {
      if (question) {
        await updateQuestion(question.id, form);
        toast.success("Pertanyaan diperbarui");
      } else {
        await createQuestion(form);
        toast.success("Pertanyaan ditambahkan");
      }
      onSaved();
    } catch (e) {
      toast.error(e?.response?.data?.detail || "Gagal menyimpan");
    } finally {
      setSaving(false);
    }
  };

  return (
    <Dialog open onOpenChange={onClose}>
      <DialogContent className="max-w-2xl" data-testid="question-dialog">
        <DialogHeader>
          <DialogTitle>{question ? "Edit Pertanyaan" : "Tambah Pertanyaan"}</DialogTitle>
        </DialogHeader>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <Label className="text-xs">Step</Label>
            <Input type="number" value={form.step} onChange={(e) => setForm({ ...form, step: parseInt(e.target.value) || 1 })} data-testid="q-step" />
          </div>
          <div>
            <Label className="text-xs">Order</Label>
            <Input type="number" value={form.order} onChange={(e) => setForm({ ...form, order: parseInt(e.target.value) || 0 })} data-testid="q-order" />
          </div>
          <div className="sm:col-span-2">
            <Label className="text-xs">Nama Step (Step Label)</Label>
            <Input value={form.step_label} onChange={(e) => setForm({ ...form, step_label: e.target.value })} data-testid="q-step-label" />
          </div>
          <div>
            <Label className="text-xs">Key (unik, snake_case)</Label>
            <Input value={form.key} onChange={(e) => setForm({ ...form, key: e.target.value })} disabled={!!question} data-testid="q-key" />
          </div>
          <div>
            <Label className="text-xs">Tipe Input</Label>
            <Select value={form.input_type} onValueChange={(v) => setForm({ ...form, input_type: v })}>
              <SelectTrigger data-testid="q-input-type"><SelectValue /></SelectTrigger>
              <SelectContent>
                {INPUT_TYPES.map((t) => <SelectItem key={t} value={t}>{t}</SelectItem>)}
              </SelectContent>
            </Select>
          </div>
          <div className="sm:col-span-2">
            <Label className="text-xs">Label Pertanyaan</Label>
            <Input value={form.label} onChange={(e) => setForm({ ...form, label: e.target.value })} data-testid="q-label" />
          </div>
          <div className="sm:col-span-2">
            <Label className="text-xs">Opsi (1 per baris, untuk radio/checkbox/select)</Label>
            <Textarea
              rows={5}
              value={optionsText}
              onChange={(e) => setForm({ ...form, options: e.target.value.split("\n").map((x) => x.trim()).filter(Boolean) })}
              data-testid="q-options"
            />
          </div>
          <label className="flex items-center gap-2 text-sm">
            <input type="checkbox" checked={form.required} onChange={(e) => setForm({ ...form, required: e.target.checked })} data-testid="q-required" />
            Wajib diisi
          </label>
        </div>
        <DialogFooter>
          <Button variant="ghost" onClick={onClose}>Batal</Button>
          <Button onClick={save} disabled={saving} data-testid="save-question-btn">
            {saving && <Loader2 size={16} className="animate-spin mr-1.5" />}Simpan
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}

function ResponsesManager() {
  const [type, setType] = useState("umum");
  const [items, setItems] = useState([]);
  const [questions, setQuestions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [viewing, setViewing] = useState(null);

  const load = async () => {
    setLoading(true);
    try {
      const [r, q] = await Promise.all([fetchResponses(type), fetchQuestions(type)]);
      setItems(r);
      setQuestions(q);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); /* eslint-disable-next-line */ }, [type]);

  const labelFor = (key) => questions.find((q) => q.key === key)?.label || key;

  const handleDelete = async (id) => {
    if (!window.confirm("Hapus respons ini?")) return;
    try {
      await deleteResponse(id);
      toast.success("Respons dihapus");
      setItems((p) => p.filter((x) => x.id !== id));
    } catch {
      toast.error("Gagal menghapus");
    }
  };

  return (
    <div data-testid="responses-manager">
      <div className="flex items-center gap-3 mb-4">
        <Select value={type} onValueChange={setType}>
          <SelectTrigger className="w-48" data-testid="responses-type-select">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="umum">Survei Umum</SelectItem>
            <SelectItem value="umkm">Survei UMKM</SelectItem>
          </SelectContent>
        </Select>
        <div className="ml-auto text-sm text-muted-foreground">
          Total: <span className="font-semibold text-foreground">{items.length}</span> respons
        </div>
      </div>

      <div className="bg-white border border-border rounded-xl overflow-hidden">
        {loading ? (
          <div className="p-12 text-center"><Loader2 className="animate-spin mx-auto text-primary" /></div>
        ) : (
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Waktu</TableHead>
                <TableHead>Ringkasan</TableHead>
                <TableHead className="w-40 text-right">Aksi</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {items.map((r) => {
                const summary = type === "umum"
                  ? `${r.answers?.profesi || "-"} • ${r.answers?.kabupaten || "-"}`
                  : `${r.answers?.sektor || "-"} • ${r.answers?.kabupaten || "-"}`;
                return (
                  <TableRow key={r.id} data-testid={`response-row-${r.id}`}>
                    <TableCell className="text-xs text-muted-foreground whitespace-nowrap">
                      {new Date(r.created_at).toLocaleString("id-ID")}
                    </TableCell>
                    <TableCell className="text-sm">{summary}</TableCell>
                    <TableCell className="text-right">
                      <Button size="sm" variant="outline" className="mr-2" onClick={() => setViewing({ r, labelFor })} data-testid={`view-${r.id}`}>Lihat</Button>
                      <Button size="sm" variant="ghost" className="text-destructive" onClick={() => handleDelete(r.id)} data-testid={`del-${r.id}`}>
                        <Trash2 size={14} />
                      </Button>
                    </TableCell>
                  </TableRow>
                );
              })}
              {!items.length && (
                <TableRow><TableCell colSpan={3} className="text-center text-muted-foreground py-8">Belum ada respons</TableCell></TableRow>
              )}
            </TableBody>
          </Table>
        )}
      </div>

      {viewing && (
        <Dialog open onOpenChange={() => setViewing(null)}>
          <DialogContent className="max-w-2xl max-h-[80vh] overflow-y-auto" data-testid="response-detail-dialog">
            <DialogHeader>
              <DialogTitle>Detail Respons</DialogTitle>
            </DialogHeader>
            <div className="space-y-3">
              {Object.entries(viewing.r.answers || {}).map(([k, v]) => (
                <div key={k} className="border-b border-border pb-3">
                  <div className="text-xs text-muted-foreground">{viewing.labelFor(k)}</div>
                  <div className="text-sm font-medium mt-0.5">
                    {Array.isArray(v) ? v.join(", ") : String(v || "—")}
                  </div>
                </div>
              ))}
            </div>
          </DialogContent>
        </Dialog>
      )}
    </div>
  );
}
