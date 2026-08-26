# Login social (Google + Discord) — guía de configuración

Este documento explica, paso a paso, cómo generar las credenciales OAuth
para que el login social de GameMetrics funcione en desarrollo local
(`localhost`). El código ya está completo y funcional — solo falta que
pongas las credenciales en `backend/.env`.

Mientras no configures un proveedor, su botón aparece **deshabilitado**
en el modal (con un tooltip "Disponible al configurar credenciales") y el
backend responde `503 Proveedor no configurado` si se le llama
directamente — nunca se cae el servidor.

## Variables de entorno involucradas

Todas van en `backend/.env` (nunca se commitean; `.env.example` documenta
el formato). Ver también la sección correspondiente en `.env.example`.

```env
OAUTH_FRONTEND_URL=http://localhost:4000
OAUTH_DEFAULT_COUNTRY=US

GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
GOOGLE_REDIRECT_URI=http://localhost:8080/auth/oauth/google/callback

DISCORD_CLIENT_ID=
DISCORD_CLIENT_SECRET=
DISCORD_REDIRECT_URI=http://localhost:8080/auth/oauth/discord/callback
```

Después de editar `backend/.env`, reconstruye/reinicia el contenedor del
backend para que tome los valores nuevos:

```bash
docker-compose up -d --build backend
```

---

## 1. Credenciales de Google

1. Ve a [Google Cloud Console](https://console.cloud.google.com/) y
   selecciona o crea un proyecto.
2. **APIs & Services → OAuth consent screen**:
   - Tipo de usuario: **External** (o Internal si usas Workspace).
   - Completa nombre de la app, email de soporte y email de contacto del
     desarrollador. No hace falta enviarlo a verificación para probar en
     local con tu propia cuenta de Google (queda en modo "Testing"; agrega
     tu email en **Test users**).
   - Scopes: no necesitas añadir nada manualmente — el backend pide
     `openid email profile`, que son scopes básicos ya cubiertos por el
     consent screen por defecto.
3. **APIs & Services → Credentials → Create Credentials → OAuth client ID**:
   - Application type: **Web application**.
   - Name: `GameMetrics (local)` (o el que prefieras).
   - **Authorized redirect URIs** — agrega **exactamente**:
     ```
     http://localhost:8080/auth/oauth/google/callback
     ```
     Esta es la URL del *backend* (puerto 8080), no la del frontend. Es a
     donde Google redirige después de que el usuario acepta.
   - No hace falta configurar "Authorized JavaScript origins" para este
     flujo (Authorization Code, no Implicit).
4. Copia el **Client ID** y el **Client secret** generados y pégalos en
   `backend/.env`:
   ```env
   GOOGLE_CLIENT_ID=tu-client-id.apps.googleusercontent.com
   GOOGLE_CLIENT_SECRET=tu-client-secret
   GOOGLE_REDIRECT_URI=http://localhost:8080/auth/oauth/google/callback
   ```

---

## 2. Credenciales de Discord

1. Ve al [Discord Developer Portal](https://discord.com/developers/applications)
   y crea una nueva aplicación (**New Application**).
2. En el menú lateral de tu app, entra a **OAuth2 → General**.
3. Copia el **Client ID**.
4. Genera/copia el **Client Secret** (botón "Reset Secret" si es la
   primera vez).
5. En **OAuth2 → General → Redirects**, agrega **exactamente**:
   ```
   http://localhost:8080/auth/oauth/discord/callback
   ```
   (De nuevo: la URL del backend, puerto 8080.)
6. Los scopes (`identify` y `email`) no se configuran aquí — el backend
   ya los pide en la URL de autorización que arma dinámicamente. No hace
   falta tocar nada más en el portal para desarrollo.
7. Pega las credenciales en `backend/.env`:
   ```env
   DISCORD_CLIENT_ID=tu-client-id
   DISCORD_CLIENT_SECRET=tu-client-secret
   DISCORD_REDIRECT_URI=http://localhost:8080/auth/oauth/discord/callback
   ```

---

## 3. Verificar que quedó bien configurado

Con el backend levantado (`docker-compose up -d --build backend`):

```bash
curl http://localhost:8080/auth/oauth/providers
# {"google":true,"discord":true}  ← ambos true si las credenciales están OK
```

Si alguno sigue en `false`, revisa que las tres variables de ese
proveedor (`*_CLIENT_ID`, `*_CLIENT_SECRET`, `*_REDIRECT_URI`) estén
presentes en `backend/.env` (no en `.env.example`) y que hayas
reconstruido el contenedor.

En el frontend (`http://localhost:4000`), abre el modal de login/registro:
los botones "Continuar con Google" / "Continuar con Discord" deben verse
habilitados. Al hacer clic, te lleva al consent screen del proveedor y,
tras aceptar, vuelves a GameMetrics ya logueado.

---

## 4. Notas sobre el flujo implementado

- **Authorization Code**, no Implicit — el `code` se intercambia por un
  `access_token` server-to-server (`backend/auth/oauth/google.py` y
  `discord.py`), el secreto nunca toca el navegador.
- **CSRF**: cada `/auth/oauth/{provider}/login` genera un `state` de un
  solo uso con expiración de 10 minutos (`backend/auth/oauth/state.py`).
  El callback lo valida y lo consume; si no coincide, se aborta.
- **Alta o login automático**: si el email del proveedor ya existe en
  `fact_users`, se hace login; si no, se crea la cuenta reutilizando
  `_create_user()` (la misma función del registro por email), marcada con
  `auth_provider='google'|'discord'` y un `password_hash` aleatorio no
  utilizable (por si más adelante el usuario quiere fijar una contraseña
  vía "Olvidé mi contraseña", puede hacerlo).
- **Email no verificado**: si el proveedor no confirma el email
  (`email_verified`/`verified` en `false`), se rechaza con
  `?error=email_not_verified` en vez de crear la cuenta.
- **País por defecto**: las cuentas creadas por login social usan
  `OAUTH_DEFAULT_COUNTRY` (por defecto `US`) porque el flujo no pasa por
  el formulario de registro. Es editable vía variable de entorno; no se
  puede cambiar después desde el perfil (misma regla que el registro
  normal).
- **Errores del usuario**: cancelar el consent, un token inválido, o un
  fallo de red durante el intercambio, siempre redirigen a
  `{OAUTH_FRONTEND_URL}/oauth-callback?error=<code>` con un mensaje
  legible en la UI — nunca un botón roto ni un 500 visible al usuario.

## 5. Producción / otro dominio

Si despliegas fuera de `localhost`, actualiza:

- `GOOGLE_REDIRECT_URI` / `DISCORD_REDIRECT_URI` a la URL pública del
  backend (y regístrala también en Google Cloud Console / Discord
  Developer Portal — **el redirect URI debe coincidir exactamente**,
  protocolo, dominio y puerto incluidos).
- `OAUTH_FRONTEND_URL` a la URL pública del frontend.
- Para el envío real de emails de recuperación de contraseña, cambia
  `EMAIL_MODE=smtp` y completa `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`,
  `SMTP_PASS`, `SMTP_FROM` en `backend/.env` (por defecto,
  `EMAIL_MODE=console` solo imprime el link en el log del backend — útil
  para desarrollo, no envía nada).
