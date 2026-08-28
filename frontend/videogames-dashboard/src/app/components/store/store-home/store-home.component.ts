import { Component, OnInit, OnDestroy, inject, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { Subscription, timeout, catchError, of } from 'rxjs';
import { StoreService, StoreGame } from '../../../services/store.service';
import { AuthService } from '../../../services/auth.service';
import { ModalService } from '../../../services/modal.service';
import { MatIconModule } from '@angular/material/icon';
import { TranslatePipe } from '@ngx-translate/core';
import { StoreGameCardComponent } from '../store-game-card/store-game-card.component';
import { GameCoverComponent } from '../../../shared/game-cover/game-cover.component';

@Component({
  selector: 'app-store-home',
  standalone: true,
  imports: [CommonModule, FormsModule, StoreGameCardComponent, MatIconModule, GameCoverComponent, TranslatePipe],
  templateUrl: './store-home.component.html',
  styleUrl: './store-home.component.scss',
})
export class StoreHomeComponent implements OnInit, OnDestroy {
  private svc = inject(StoreService);
  private auth = inject(AuthService);
  private modal = inject(ModalService);
  private cdr = inject(ChangeDetectorRef);
  private router = inject(Router);
  private authSub?: Subscription;

  loading = true;
  featured: StoreGame[] = [];
  newReleases: StoreGame[] = [];
  popular: StoreGame[] = [];
  freeGames: StoreGame[] = [];
  quickGenres: string[] = [];
  isLoggedIn = false;
  spotIndex = 0;
  spotHoverSlug: string | null = null;
  homeSearch = '';

  get visibleFeatured(): StoreGame[] {
    if (this.featured.length <= 3) return this.featured;
    const n = this.featured.length;
    const prev = (this.spotIndex - 1 + n) % n;
    const next = (this.spotIndex + 1) % n;
    return [this.featured[prev], this.featured[this.spotIndex], this.featured[next]];
  }

  ngOnInit(): void {
    this.authSub = this.auth.currentUser$.subscribe(u => {
      this.isLoggedIn = !!u;
      this.cdr.detectChanges();
    });

    this.svc.getFilters().subscribe({
      next: (f) => {
        this.quickGenres = f.genres.slice(0, 8);
        this.cdr.detectChanges();
      },
      error: () => {},
    });

    // Carga por sección: un endpoint lento no bloquea toda la tienda.
    const load = <T>(obs: ReturnType<StoreService['getFeatured']>, assign: (v: StoreGame[]) => void) => {
      obs.pipe(
        timeout(8000),
        catchError(() => of([] as StoreGame[])),
      ).subscribe({
        next: (games) => {
          assign(games);
          this.loading = false;
          this.cdr.detectChanges();
        },
      });
    };

    load(this.svc.getFeatured(), (g) => { this.featured = g; });
    load(this.svc.getNewReleases(), (g) => { this.newReleases = g; });
    load(this.svc.getPopular(), (g) => { this.popular = g; });
    load(this.svc.getFreeGames(), (g) => { this.freeGames = g; });
  }

  ngOnDestroy(): void {
    this.authSub?.unsubscribe();
  }

  setSpot(i: number): void {
    this.spotIndex = i;
    this.cdr.detectChanges();
  }

  nextSpot(): void {
    if (!this.featured.length) return;
    this.spotIndex = (this.spotIndex + 1) % this.featured.length;
    this.cdr.detectChanges();
  }

  prevSpot(): void {
    if (!this.featured.length) return;
    this.spotIndex = (this.spotIndex - 1 + this.featured.length) % this.featured.length;
    this.cdr.detectChanges();
  }

  setSpotHover(slug: string): void {
    this.spotHoverSlug = slug;
    this.cdr.detectChanges();
  }

  clearSpotHover(): void {
    this.spotHoverSlug = null;
    this.cdr.detectChanges();
  }

  goToDetail(slug: string): void {
    this.router.navigate(['/store/game', slug]);
  }

  goToCatalog(filter?: string, openFilters = false): void {
    const queryParams: Record<string, string> = {};
    if (filter === 'free') queryParams['price_filter'] = 'free';
    if (openFilters) queryParams['filters'] = 'open';
    this.router.navigate(['/store/catalog'], { queryParams });
  }

  goGenre(genre: string): void {
    this.router.navigate(['/store/catalog'], {
      queryParams: { genre, filters: 'open' },
    });
  }

  openLogin(): void {
    this.modal.openAuthModal();
  }

  goSearch(): void {
    const q = this.homeSearch.trim();
    if (q) {
      this.router.navigate(['/store/catalog'], { queryParams: { search: q } });
      return;
    }
    this.goToCatalog(undefined, true);
  }
}
