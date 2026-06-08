# Skill: send-email

## Comando
`/send-email`

## Cuándo usarlo
Cuando el usuario pide enviar un email desde `alberto.matamoros@cobblights.pro`. Funciona con cualquier destinatario. Usa Hostinger SMTP (ya verificado, mismo que Vaultwarden).

## Comportamiento

1. Si el usuario ya redactó el email en la conversación → usar ese contenido directamente
2. Si el usuario da instrucciones generales → redactar primero y mostrar el borrador para confirmación
3. **Siempre confirmar antes de enviar** — mostrar To, Subject y body, esperar aprobación explícita
4. Después de enviar, reportar éxito o error

## Implementación

Usa Python con `smtplib` vía Bash. Las credenciales están en `.tokens.db` pero se pueden usar directamente:

```bash
python3 << 'EOF'
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

SMTP_HOST = "smtp.hostinger.com"
SMTP_PORT = 465
FROM = "alberto.matamoros@cobblights.pro"
PASSWORD = "Albertico13&@"

to = "DESTINATARIO"
subject = "ASUNTO"
body_html = """CUERPO_HTML"""

msg = MIMEMultipart("alternative")
msg["From"] = f"Alberto Matamoros — Electrical Masters <{FROM}>"
msg["To"] = to
msg["Subject"] = subject
msg.attach(MIMEText(body_html, "html"))

with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT) as server:
    server.login(FROM, PASSWORD)
    server.sendmail(FROM, to, msg.as_string())

print(f"Sent to {to}")
EOF
```

## Formato del From
Siempre usar nombre completo:
```
Alberto Matamoros — Electrical Masters <alberto.matamoros@cobblights.pro>
```

## Firma estándar (incluir al final del body HTML)
```html
<br><br>
<p style="color:#666;font-size:14px">
Alberto Matamoros<br>
<strong>Electrical Masters — Lights and More</strong><br>
(786) 847-9619 | <a href="https://cobblights.pro">cobblights.pro</a>
</p>
```

## Notas
- SMTP_PORT 465 = SSL directo (no STARTTLS) — usar `SMTP_SSL`, no `SMTP`
- Si el cuerpo es solo texto plano, usar `MIMEText(body, "plain")` en vez de HTML
- Para Resend (lunara.video únicamente): token en `.tokens.db` client=lunara app=resend
- Para agregar cobblights.pro a Resend: Resend dashboard → Domains → Add → verificar DNS en Hostinger
