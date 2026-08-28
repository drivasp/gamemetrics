import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';
import { AuthService } from '../services/auth.service';

export function permissionGuard(permission: string): CanActivateFn {
  return () => {
    const auth = inject(AuthService);
    const router = inject(Router);
    if (!auth.isLoggedIn()) {
      router.navigate(['/store']);
      return false;
    }
    if (!auth.hasPermission(permission)) {
      router.navigate(['/store']);
      return false;
    }
    return true;
  };
}
