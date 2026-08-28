import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { MatIconModule } from '@angular/material/icon';

interface SavedCard {
  brand: string;
  last4: string;
  exp: string;
  primary: boolean;
}

@Component({
  selector: 'app-account-payments',
  standalone: true,
  imports: [CommonModule, RouterLink, MatIconModule],
  templateUrl: './account-payments.component.html',
  styleUrl: './account-payments.component.scss',
})
export class AccountPaymentsComponent {
  readonly cards: SavedCard[] = [
    { brand: 'Visa', last4: '4242', exp: '12/28', primary: true },
  ];

  readonly walletEnabled = true;
}
