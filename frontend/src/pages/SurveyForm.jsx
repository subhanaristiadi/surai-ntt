import { useEffect, useMemo, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { toast } from "sonner";
import { ArrowLeft, ArrowRight, Loader2, CheckCircle2 } from "lucide-react";
import { Button } from "../components/ui/button";
import { Input } from "../components/ui/input";
import { Textarea } from "../components/ui/textarea";
import { Label } from "../components/ui/label";
import { RadioGroup, RadioGroupItem } from "../components/ui/radio-group";
import { Checkbox } from "../components/ui/checkbox";
import { Progress } from "../components/ui/progress";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "../components/ui/select";
import { fetchQuestions, submitResponse } from "../lib/api";

const SURVEY_META = {
  umum: {
    title: "Survei Literasi AI — Masyarakat Umum",
    subtitle: "Bantu kami memetakan kebutuhan literasi AI Anda. Partisipasi sukarela, data dijaga kerahasiaannya.",
    accent: "primary",
  },
  umkm: {
    title: "Survei Literasi AI — UMKM & Industri",
    subtitle: "Masukan Anda akan membentuk program pelatihan AI untuk pelaku usaha NTT. Partisipasi sukarela, data rahasia.",
    accent: "secondary",
  },
};

export default function SurveyForm() {
  const { type } = useParams();
  const navigate = useNavigate();
  const meta = SURVEY_META[type] || SURVEY_META.umum;

  const [questions, setQuestions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [stepIndex, setStepIndex] = useState(0);
  const [answers, setAnswers] = useState({});

  useEffect(() => {
    let active = true;
    setLoading(true);
    fetchQuestions(type)
      .then((data) => {
        if (!active) return;
        setQuestions(data);
        setStepIndex(0);
        setAnswers({});
      })
      .catch(() => toast.error("Gagal memuat pertanyaan survei"))
      .finally(() => active && setLoading(false));
    return () => {
      active = false;
    };
  }, [type]);

  const steps = useMemo(() => {
    const map = new Map();
    for (const q of questions) {
      if (!map.has(q.step)) map.set(q.step, { step: q.step, label: q.step_label, questions: [] });
      map.get(q.step).questions.push(q);
    }
    return Array.from(map.values()).sort((a, b) => a.step - b.step);
  }, [questions]);

  const currentStep = steps[stepIndex];
  const progress = steps.length ? ((stepIndex + 1) / steps.length) * 100 : 0;

  const setAnswer = (key, value) => setAnswers((p) => ({ ...p, [key]: value }));

  const validateStep = () => {
    if (!currentStep) return false;
    for (const q of currentStep.questions) {
      const v = answers[q.key];
      if (q.required) {
        if (v === undefined || v === null || v === "") {
          toast.error(`Mohon isi: ${q.label}`);
          return false;
        }
        if (Array.isArray(v) && v.length === 0) {
          toast.error(`Mohon pilih minimal satu opsi: ${q.label}`);
          return false;
        }
        if (q.input_type === "consent" && v !== true) {
          toast.error("Mohon centang persetujuan untuk melanjutkan");
          return false;
        }
      }
      if (q.max_select && Array.isArray(v) && v.length > q.max_select) {
        toast.error(`Maksimal ${q.max_select} pilihan untuk: ${q.label}`);
        return false;
      }
    }
    return true;
  };

  const handleNext = () => {
    if (!validateStep()) return;
    if (stepIndex < steps.length - 1) {
      setStepIndex(stepIndex + 1);
      window.scrollTo({ top: 0, behavior: "smooth" });
    } else {
      handleSubmit();
    }
  };

  const handleSubmit = async () => {
    setSubmitting(true);
    try {
      await submitResponse(type, answers);
      toast.success("Terima kasih, jawaban Anda berhasil disimpan!");
      navigate("/terima-kasih");
    } catch {
      toast.error("Gagal mengirim jawaban. Coba lagi.");
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div className="max-w-3xl mx-auto py-32 px-6 text-center" data-testid="survey-loading">
        <Loader2 className="animate-spin mx-auto text-primary" size={32} />
        <div className="mt-4 text-muted-foreground">Memuat pertanyaan…</div>
      </div>
    );
  }

  if (!steps.length) {
    return (
      <div className="max-w-3xl mx-auto py-32 px-6 text-center" data-testid="survey-empty">
        <div className="text-muted-foreground">Belum ada pertanyaan. Silakan hubungi admin.</div>
      </div>
    );
  }

  return (
    <div className="bg-muted/30 min-h-[80vh] py-12 sm:py-16" data-testid={`survey-page-${type}`}>
      <div className="max-w-3xl mx-auto px-4 sm:px-6">
        <div className="text-xs uppercase tracking-[0.2em] text-secondary font-semibold">
          {type === "umum" ? "Masyarakat Umum" : "UMKM & Industri"}
        </div>
        <h1 className="font-display font-bold text-3xl sm:text-4xl mt-2 tracking-tight text-balance">
          {meta.title}
        </h1>
        <p className="text-muted-foreground mt-2">{meta.subtitle}</p>

        <div className="mt-6 flex items-center justify-between text-sm">
          <div className="font-medium text-foreground" data-testid="survey-step-label">
            Langkah {stepIndex + 1} dari {steps.length} — {currentStep.label}
          </div>
          <div className="text-muted-foreground">{Math.round(progress)}%</div>
        </div>
        <Progress value={progress} className="mt-2" data-testid="survey-progress" />

        <div className="mt-8 bg-white border border-border rounded-xl p-6 sm:p-8 space-y-7" data-testid="survey-step-card">
          {currentStep.questions.map((q) => (
            <QuestionField
              key={q.id}
              question={q}
              value={answers[q.key]}
              onChange={(v) => setAnswer(q.key, v)}
            />
          ))}

          <div className="flex items-center justify-between pt-4 border-t border-border">
            <Button
              variant="ghost"
              onClick={() => setStepIndex(Math.max(0, stepIndex - 1))}
              disabled={stepIndex === 0 || submitting}
              data-testid="survey-prev-btn"
            >
              <ArrowLeft size={16} className="mr-1" /> Sebelumnya
            </Button>
            <Button
              onClick={handleNext}
              disabled={submitting}
              className="bg-primary hover:bg-primary/90"
              data-testid="survey-next-btn"
            >
              {submitting ? (
                <Loader2 className="animate-spin mr-2" size={16} />
              ) : stepIndex === steps.length - 1 ? (
                <CheckCircle2 size={16} className="mr-1" />
              ) : null}
              {stepIndex === steps.length - 1 ? "Kirim Survei" : "Selanjutnya"}
              {stepIndex !== steps.length - 1 && <ArrowRight size={16} className="ml-1" />}
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}

function QuestionField({ question, value, onChange }) {
  const { input_type, label, options = [], required, key, max_select } = question;
  const testid = `q-${key}`;

  return (
    <div data-testid={`field-${key}`}>
      <Label className="text-sm font-semibold text-foreground leading-snug block">
        {label}
        {required && <span className="text-secondary ml-1">*</span>}
      </Label>

      {input_type === "consent" && (
        <label
          className={`mt-3 flex items-start gap-3 px-4 py-3 rounded-lg border cursor-pointer transition-colors ${
            value === true ? "border-primary bg-primary/5" : "border-border hover:border-primary/40"
          }`}
          data-testid={`${testid}-consent`}
        >
          <Checkbox checked={value === true} onCheckedChange={(c) => onChange(c === true)} />
          <span className="text-sm leading-snug">{options[0] || "Ya, saya setuju"}</span>
        </label>
      )}

      {input_type === "scale" && (
        <div className="mt-3" data-testid={`${testid}-scale`}>
          <div className="flex flex-wrap gap-2">
            {options.map((opt) => (
              <button
                type="button"
                key={opt}
                onClick={() => onChange(opt)}
                data-testid={`${testid}-scale-${opt}`}
                className={`min-w-[44px] h-11 px-3 rounded-md border text-sm font-semibold transition-all ${
                  value === opt
                    ? "border-primary bg-primary text-primary-foreground shadow-sm -translate-y-0.5"
                    : "border-border bg-white text-foreground hover:border-primary/40"
                }`}
              >
                {opt}
              </button>
            ))}
          </div>
          <div className="flex justify-between text-[11px] text-muted-foreground mt-2 px-1">
            <span>{options.length === 5 ? "Sangat rendah" : "Tidak bergantung"}</span>
            <span>{options.length === 5 ? "Sangat tinggi" : "Sangat tinggi"}</span>
          </div>
        </div>
      )}

      {input_type === "text" && (
        <Input
          className="mt-2.5"
          value={value || ""}
          onChange={(e) => onChange(e.target.value)}
          data-testid={`${testid}-input`}
        />
      )}

      {input_type === "textarea" && (
        <Textarea
          className="mt-2.5 min-h-[100px]"
          value={value || ""}
          onChange={(e) => onChange(e.target.value)}
          data-testid={`${testid}-textarea`}
        />
      )}

      {input_type === "number" && (
        <Input
          type="number"
          className="mt-2.5"
          value={value || ""}
          onChange={(e) => onChange(e.target.value)}
          data-testid={`${testid}-number`}
        />
      )}

      {input_type === "radio" && (
        <RadioGroup
          className="mt-3 grid grid-cols-1 sm:grid-cols-2 gap-2.5"
          value={value || ""}
          onValueChange={onChange}
          data-testid={`${testid}-radio`}
        >
          {options.map((opt) => (
            <label
              key={opt}
              className={`flex items-center gap-3 px-4 py-3 rounded-lg border cursor-pointer transition-colors ${
                value === opt ? "border-primary bg-primary/5" : "border-border hover:border-primary/40"
              }`}
              data-testid={`${testid}-radio-${opt.slice(0, 24).replace(/\s/g, "-")}`}
            >
              <RadioGroupItem value={opt} />
              <span className="text-sm leading-snug">{opt}</span>
            </label>
          ))}
        </RadioGroup>
      )}

      {input_type === "checkbox" && (
        <div className="mt-3">
          {max_select && (
            <div className="text-xs text-muted-foreground mb-2">
              Maksimal {max_select} pilihan ({Array.isArray(value) ? value.length : 0}/{max_select})
            </div>
          )}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            {options.map((opt) => {
              const arr = Array.isArray(value) ? value : [];
              const checked = arr.includes(opt);
              const atLimit = max_select && arr.length >= max_select && !checked;
              return (
                <label
                  key={opt}
                  className={`flex items-center gap-3 px-4 py-3 rounded-lg border cursor-pointer transition-colors ${
                    checked
                      ? "border-secondary bg-secondary/5"
                      : atLimit
                      ? "border-border opacity-50 cursor-not-allowed"
                      : "border-border hover:border-secondary/40"
                  }`}
                  data-testid={`${testid}-checkbox-${opt.slice(0, 24).replace(/\s/g, "-")}`}
                >
                  <Checkbox
                    checked={checked}
                    disabled={atLimit}
                    onCheckedChange={(c) => {
                      if (c) onChange([...arr, opt]);
                      else onChange(arr.filter((x) => x !== opt));
                    }}
                  />
                  <span className="text-sm leading-snug">{opt}</span>
                </label>
              );
            })}
          </div>
        </div>
      )}

      {input_type === "select" && (
        <Select value={value || ""} onValueChange={onChange}>
          <SelectTrigger className="mt-2.5" data-testid={`${testid}-select`}>
            <SelectValue placeholder="Pilih salah satu…" />
          </SelectTrigger>
          <SelectContent>
            {options.map((opt) => (
              <SelectItem key={opt} value={opt} data-testid={`${testid}-option-${opt.slice(0, 24).replace(/\s/g, "-")}`}>
                {opt}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      )}
    </div>
  );
}
