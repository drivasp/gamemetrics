import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatIconModule } from '@angular/material/icon';

@Component({
  selector: 'app-account-rewards',
  standalone: true,
  imports: [CommonModule, MatIconModule],
  templateUrl: './account-rewards.component.html',
  styleUrl: './account-rewards.component.scss',
})
export class AccountRewardsComponent {
  readonly previews = [
    { icon: 'shopping_bag', title: 'Primera compra', desc: 'Completa tu primera adquisición en la tienda' },
    { icon: 'groups', title: 'Jugar en compañía', desc: 'Añade amigos y comparte tu biblioteca' },
    { icon: 'star', title: 'Coleccionista', desc: 'Acumula títulos en tu biblioteca' },
  ];
}
