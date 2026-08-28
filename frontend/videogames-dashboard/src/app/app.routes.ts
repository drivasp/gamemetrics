import { Routes } from '@angular/router';
import { DashboardComponent } from './components/dashboard/dashboard.component';
import { EmpresaComponent } from './components/empresa/empresa.component';
import { DimensionesComponent } from './components/dimensiones/dimensiones.component';
import { StoreHomeComponent } from './components/store/store-home/store-home.component';
import { StoreCatalogComponent } from './components/store/store-catalog/store-catalog.component';
import { StoreGameDetailComponent } from './components/store/store-game-detail/store-game-detail.component';
import { ProfileComponent } from './components/auth/profile/profile.component';
import { ResetPasswordComponent } from './components/auth/reset-password/reset-password.component';
import { OAuthCallbackComponent } from './components/auth/oauth-callback/oauth-callback.component';
import { AboutComponent } from './components/about/about.component';
import { HowItWorksComponent } from './components/about/how-it-works.component';
import { ContactComponent } from './components/about/contact.component';
import { CartComponent } from './components/cart/cart.component';
import { LibraryComponent } from './components/library/library.component';
import { PaymentComponent } from './components/payment/payment.component';
import { PaymentSuccessComponent } from './components/payment/payment-success.component';
import { WalletComponent } from './components/wallet/wallet.component';
import { GiftsComponent } from './components/gifts/gifts.component';
import { FriendsComponent } from './components/friends/friends.component';
import { SupportComponent } from './components/support/support.component';
import { PartnerComponent } from './components/partner/partner.component';
import { FamilyComponent } from './components/family/family.component';
import { AdminComponent } from './components/admin/admin.component';
import { ReportsCatalogComponent } from './components/reports/reports-catalog.component';
import { ReportViewerComponent } from './components/reports/report-viewer.component';
import { MarketplaceComponent } from './components/marketplace/marketplace.component';
import { AccountShellComponent } from './components/account/account-shell.component';
import { AccountSettingsComponent } from './components/account/account-settings.component';
import { AccountSecurityComponent } from './components/account/account-security.component';
import { AccountPreferencesComponent } from './components/account/account-preferences.component';
import { AccountPaymentsComponent } from './components/account/account-payments.component';
import { AccountTransactionsComponent } from './components/account/account-transactions.component';
import { AccountWalletComponent } from './components/account/account-wallet.component';
import { AccountRedeemComponent } from './components/account/account-redeem.component';
import { AccountRewardsComponent } from './components/account/account-rewards.component';
import { DiscountConfigComponent } from './components/admin/discount-config.component';
import { CouponsAdminComponent } from './components/admin/coupons-admin.component';
import { MarketingComponent } from './components/marketing/marketing.component';
import { MarketingApprovalsComponent } from './components/marketing/marketing-approvals.component';
import { authGuard } from './guards/auth.guard';
import { adminGuard } from './guards/admin.guard';
import { opsGuard } from './guards/ops.guard';
import { permissionGuard } from './guards/permission.guard';

export const routes: Routes = [
  { path: '', component: DashboardComponent, pathMatch: 'full', canActivate: [opsGuard] },
  { path: 'games', redirectTo: '', pathMatch: 'full' },
  { path: 'empresa', component: EmpresaComponent, canActivate: [opsGuard] },
  { path: 'dimensiones', component: DimensionesComponent, canActivate: [opsGuard] },
  { path: 'reports', component: ReportsCatalogComponent, canActivate: [opsGuard] },
  { path: 'reports/:code', component: ReportViewerComponent, canActivate: [opsGuard] },
  { path: 'store', component: StoreHomeComponent },
  { path: 'store/catalog', component: StoreCatalogComponent },
  { path: 'store/game/:slug', component: StoreGameDetailComponent },
  { path: 'my-cart', component: CartComponent, canActivate: [authGuard] },
  { path: 'my-library', component: LibraryComponent, canActivate: [authGuard] },
  { path: 'payment', component: PaymentComponent, canActivate: [authGuard] },
  { path: 'payment/success', component: PaymentSuccessComponent, canActivate: [authGuard] },
  { path: 'my-wallet', component: WalletComponent, canActivate: [authGuard] },
  { path: 'my-marketplace', component: MarketplaceComponent, canActivate: [authGuard] },
  { path: 'my-gifts', component: GiftsComponent, canActivate: [authGuard] },
  { path: 'my-friends', component: FriendsComponent, canActivate: [authGuard] },
  { path: 'my-support', component: SupportComponent, canActivate: [authGuard] },
  { path: 'my-partner', component: PartnerComponent, canActivate: [authGuard] },
  { path: 'my-family', component: FamilyComponent, canActivate: [authGuard] },
  { path: 'admin', component: AdminComponent, canActivate: [authGuard, adminGuard] },
  { path: 'admin/discount-config', component: DiscountConfigComponent, canActivate: [authGuard, permissionGuard('discount.config')] },
  { path: 'admin/coupons', component: CouponsAdminComponent, canActivate: [authGuard, permissionGuard('discount.approve')] },
  { path: 'marketing', component: MarketingComponent, canActivate: [authGuard, permissionGuard('discount.propose')] },
  { path: 'marketing/aprobaciones', component: MarketingApprovalsComponent, canActivate: [authGuard, permissionGuard('discount.approve')] },
  { path: 'profile', component: ProfileComponent, canActivate: [authGuard] },
  {
    path: 'account',
    component: AccountShellComponent,
    canActivate: [authGuard],
    children: [
      { path: '', component: AccountSettingsComponent },
      { path: 'security', component: AccountSecurityComponent },
      { path: 'preferences', component: AccountPreferencesComponent },
      { path: 'payments', component: AccountPaymentsComponent },
      { path: 'transactions', component: AccountTransactionsComponent },
      { path: 'wallet', component: AccountWalletComponent },
      { path: 'redeem', component: AccountRedeemComponent },
      { path: 'rewards', component: AccountRewardsComponent },
    ],
  },
  { path: 'reset-password', component: ResetPasswordComponent },
  { path: 'oauth-callback', component: OAuthCallbackComponent },
  { path: 'about', component: AboutComponent },
  { path: 'how-it-works', component: HowItWorksComponent },
  { path: 'contact', component: ContactComponent },
];
