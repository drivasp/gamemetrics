import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatIconModule } from '@angular/material/icon';

@Component({
  selector: 'app-account-redeem',
  standalone: true,
  imports: [CommonModule, MatIconModule],
  templateUrl: './account-redeem.component.html',
  styleUrl: './account-redeem.component.scss',
})
export class AccountRedeemComponent {}
