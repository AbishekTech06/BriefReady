import { Component } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';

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

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [FormsModule],
  templateUrl: './app.html',
  styleUrl: './app.scss'
})
export class App {
  request = '';
  analyzed = false;
  loading = false;
  errorMessage = '';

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

  constructor(private http: HttpClient) {}

  analyzeRequest() {
    const source = this.request.trim();

    if (!source) {
      alert('Please paste a client request first.');
      return;
    }

    this.loading = true;
    this.errorMessage = '';
    this.analyzed = false;

    this.http.post<AnalysisResponse>(
      'https://briefready-backend-snej.onrender.com/api/analyze',
      { request: source }
    ).subscribe({
      next: (response) => {
        this.requirements = response.requirements;
        this.deliverables = response.deliverables;
        this.questions = response.questions;
        this.brief = response.brief;
        this.summary = response.summary;

        this.analyzed = true;
        this.loading = false;
      },
      error: () => {
        this.loading = false;
        this.errorMessage =
          'Unable to connect to BriefReady server. Please check the backend.';
      }
    });
  }

  copyBrief() {
    navigator.clipboard.writeText(this.brief)
      .then(() => alert('Project brief copied!'))
      .catch(() => alert('Unable to copy the brief.'));
  }
}