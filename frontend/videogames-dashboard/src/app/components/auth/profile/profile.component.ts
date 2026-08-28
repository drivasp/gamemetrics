import { Component, OnInit, inject, ChangeDetectorRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, RouterLink } from '@angular/router';
import { AuthService, User } from '../../../services/auth.service';
import { MatIconModule } from '@angular/material/icon';
import { WishlistService, WishlistItem } from '../../../services/wishlist.service';
import { GameCoverComponent } from '../../../shared/game-cover/game-cover.component';
import { LibraryService } from '../../../services/library.service';

@Component({
  selector: 'app-profile',
  standalone: true,
  imports: [CommonModule, RouterLink, MatIconModule, GameCoverComponent],
  templateUrl: './profile.component.html',
  styleUrl: './profile.component.scss',
})
export class ProfileComponent implements OnInit {
  private auth = inject(AuthService);
  private wishlist = inject(WishlistService);
  private library = inject(LibraryService);
  private router = inject(Router);
  private cdr = inject(ChangeDetectorRef);

  user: User | null = null;
  wishlistItems: WishlistItem[] = [];
  purchasedCount = 0;
  loadingWishlist = true;

  ngOnInit(): void {
    this.user = this.auth.getCurrentUser();
    this.auth.getProfile().subscribe({
      next: (u) => { this.user = u; this.cdr.detectChanges(); },
      error: () => {},
    });
    this._loadWishlist();
    this.library.getLibrary().subscribe({
      next: (items) => {
        this.purchasedCount = items.length;
        this.cdr.detectChanges();
      },
      error: () => {},
    });
  }

  private _loadWishlist(): void {
    this.loadingWishlist = true;
    this.wishlist.getWishlist().subscribe({
      next: (items) => {
        this.wishlistItems = items;
        this.loadingWishlist = false;
        this.cdr.detectChanges();
      },
      error: () => { this.loadingWishlist = false; this.cdr.detectChanges(); },
    });
  }

  removeFromWishlist(slug: string): void {
    this.wishlist.removeFromWishlist(slug).subscribe({
      next: () => {
        this.wishlistItems = this.wishlistItems.filter(i => i.game_slug !== slug);
        this.cdr.detectChanges();
      },
      error: () => {},
    });
  }

  goToGame(slug: string): void {
    if (!slug?.trim()) {
      this.router.navigate(['/store']);
      return;
    }
    this.router.navigate(['/store/game', slug]);
  }

  logout(): void {
    this.auth.logout();
    this.router.navigate(['/store']);
  }

  get avatarLabel(): string {
    const name = this.user?.display_name || this.user?.email || '?';
    return name.charAt(0).toUpperCase();
  }
}
