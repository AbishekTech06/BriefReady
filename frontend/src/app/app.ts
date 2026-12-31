import { ChangeDetectorRef, Component, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';

interface Requirement {
  text: string;
  status: 'Confirmed' | 'Unclear' | 'Missing';
  quote: string;
}

interface AnalysisResponse {
  requirements: Requirement[];
  deliverables: string[];
  questions: string[];
  brief: string;
  summary: {
    total: number;
    confirmed: number;
    unclear: number;
    missing: number;
  };
}

interface HealthResponse {
  status: string;
  project: string;
  ai_enabled: boolean;
  model: string;
}

type NavSection = 'overview' | 'analyzer' | 'requirements' | 'deliverables';

const STORAGE_KEY = 'briefready_last_analysis';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [FormsModule],
  templateUrl: './app.html',
  styleUrl: './app.scss'
})
export class App implements OnInit {
  private readonly apiBaseUrl = 'https://briefready-backend-snej.onrender.com';

  request = '';
  analyzed = false;
  loading = false;
  errorMessage = '';
  activeSection: NavSection = 'overview';

  backendStatus: 'checking' | 'online' | 'offline' = 'checking';
  aiEnabled = false;
  copied = false;

  requirements: Requirement[] = [];
  questions: string[] = [];
  deliverables: string[] = [];
  brief = '';

  summary = {
    total: 0,
    confirmed: 0,
    unclear: 0,
    missing: 0
  };

  constructor(
    private http: HttpClient,
    private cdr: ChangeDetectorRef
  ) {}

  ngOnInit(): void {
    this.restoreSavedAnalysis();
    this.checkBackendHealth();
  }

  checkBackendHealth(): void {
    this.backendStatus = 'checking';
    this.http.get<HealthResponse>(`${this.apiBaseUrl}/api/health`).subscribe({
      next: (health) => {
        this.backendStatus = health.status === 'healthy' ? 'online' : 'offline';
        this.aiEnabled = Boolean(health.ai_enabled);
        this.cdr.detectChanges();
      },
      error: () => {
        this.backendStatus = 'offline';
        this.aiEnabled = false;
        this.cdr.detectChanges();
      }
    });
  }

  selectSection(section: NavSection): void {
    this.activeSection = section;
    const element = document.getElementById(section);
    if (element) {
      element.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  }

  get confirmedCount(): number {
    return this.requirements.filter((r) => r.status === 'Confirmed').length;
  }

  get unclearCount(): number {
    return this.requirements.filter((r) => r.status === 'Unclear').length;
  }

  get missingCount(): number {
    return this.requirements.filter((r) => r.status === 'Missing').length;
  }

  analyzeRequest(): void {
    const source = this.request.trim();

    if (!source) {
      this.errorMessage = 'Please paste a client request before analyzing.';
      return;
    }

    this.loading = true;
    this.errorMessage = '';
    this.analyzed = false;

    this.http.post<AnalysisResponse>(
      `${this.apiBaseUrl}/api/analyze`,
      { request: source }
    ).subscribe({
      next: (response) => {
        this.requirements = response.requirements ?? [];
        this.deliverables = response.deliverables ?? [];
        this.questions = response.questions ?? [];
        this.brief = response.brief ?? '';
        this.summary = response.summary ?? {
          total: this.requirements.length,
          confirmed: this.confirmedCount,
          unclear: this.unclearCount,
          missing: this.missingCount
        };

        this.backendStatus = 'online';
        this.analyzed = true;
        this.loading = false;
        this.activeSection = 'requirements';
        this.saveAnalysis(source);
        this.cdr.detectChanges();
      },
      error: (err: HttpErrorResponse) => {
        this.loading = false;
        if (err.status === 0) {
          this.errorMessage =
            'Unable to reach BriefReady API (network or CORS error). Please check that the backend is online and allows this origin.';
        } else if (err.error?.detail) {
          this.errorMessage = String(err.error.detail);
        } else {
          this.errorMessage = `Analysis failed (HTTP ${err.status}). Please try again.`;
        }
        this.cdr.detectChanges();
      }
    });
  }

  copyBrief(): void {
    if (!this.brief) {
      return;
    }
    navigator.clipboard.writeText(this.brief)
      .then(() => {
        this.copied = true;
        this.cdr.detectChanges();
        setTimeout(() => {
          this.copied = false;
          this.cdr.detectChanges();
        }, 2000);
      })
      .catch(() => {
        this.errorMessage = 'Unable to copy the brief to clipboard.';
        this.cdr.detectChanges();
      });
  }

  private saveAnalysis(source: string): void {
    try {
      localStorage.setItem(
        STORAGE_KEY,
        JSON.stringify({
          request: source,
          requirements: this.requirements,
          deliverables: this.deliverables,
          questions: this.questions,
          brief: this.brief,
          summary: this.summary
        })
      );
    } catch {
      // Ignore storage quota or privacy-mode errors
    }
  }

  private restoreSavedAnalysis(): void {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (!saved) {
        return;
      }
      const parsed = JSON.parse(saved);
      if (parsed && Array.isArray(parsed.requirements) && parsed.brief) {
        this.request = parsed.request ?? '';
        this.requirements = parsed.requirements;
        this.deliverables = parsed.deliverables ?? [];
        this.questions = parsed.questions ?? [];
        this.brief = parsed.brief;
        this.summary = parsed.summary ?? {
          total: this.requirements.length,
          confirmed: this.confirmedCount,
          unclear: this.unclearCount,
          missing: this.missingCount
        };
        this.analyzed = true;
      }
    } catch {
      // Ignore malformed stored state
    }
  }
}
