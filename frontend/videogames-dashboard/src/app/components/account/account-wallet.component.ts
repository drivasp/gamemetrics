import { Component } from '@angular/core';
import { WalletComponent } from '../wallet/wallet.component';

@Component({
  selector: 'app-account-wallet',
  standalone: true,
  imports: [WalletComponent],
  template: `<app-wallet [embedded]="true" />`,
  styles: [`:host { display: block; }`],
})
export class AccountWalletComponent {}
