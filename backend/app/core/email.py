"""
Email Service Module for Centro de Carreiras API.

Provides email sending functionality using Resend.
"""

import logging
from html import escape as html_escape
from typing import Literal, Optional
from .config import settings

logger = logging.getLogger(__name__)

# Try to import resend, gracefully handle if not available
try:
    import resend
    RESEND_AVAILABLE = True
except ImportError:
    RESEND_AVAILABLE = False
    logger.warning("Resend package not installed. Email sending will be disabled.")


class EmailService:
    """Email service using Resend."""

    def __init__(self):
        self.enabled = False
        if RESEND_AVAILABLE and settings.RESEND_API_KEY:
            resend.api_key = settings.RESEND_API_KEY
            self.enabled = True
            logger.info("Email service initialized successfully")
        else:
            if not settings.RESEND_API_KEY:
                logger.warning("Resend API key not configured. Email sending will be disabled.")

    def send_email(
        self,
        to: list[str],
        subject: str,
        html: str,
        cc: Optional[list[str]] = None,
        bcc: Optional[list[str]] = None,
        reply_to: Optional[str] = None,
    ) -> dict:
        """
        Send an email using Resend.

        Args:
            to: List of recipient email addresses
            subject: Email subject
            html: HTML email content
            cc: Optional list of CC recipients
            bcc: Optional list of BCC recipients
            reply_to: Optional reply-to address

        Returns:
            dict with 'success' and 'id' or 'error'
        """
        if not self.enabled:
            logger.warning("Email service not enabled. Skipping email send.")
            return {"success": False, "error": "Email service not configured"}

        try:
            params = {
                "from": settings.EMAIL_FROM_ADDRESS,
                "to": to,
                "subject": subject,
                "html": html,
            }

            if cc:
                params["cc"] = cc

            if bcc:
                params["bcc"] = bcc

            if reply_to:
                params["reply_to"] = reply_to

            response = resend.Emails.send(params)
            logger.info(f"Email sent successfully to {to}")
            return {"success": True, "id": response.get("id")}
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return {"success": False, "error": str(e)}

    def send_session_request_to_mentor(
        self,
        mentor_name: str,
        mentor_email: str,
        student_name: str,
        student_email: str,
        message: str,
    ) -> dict:
        """
        Send session request notification to mentor.

        Args:
            mentor_name: Mentor's display name
            mentor_email: Mentor's email address
            student_name: Student's display name
            student_email: Student's email address
            message: Student's message to the mentor

        Returns:
            dict with 'success' and 'id' or 'error'
        """
        subject = f"Centro de Carreiras - Nova solicitação de mentoria de {student_name}"

        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif; background-color: #f5f5f5;">
    <div style="max-width: 600px; margin: 0 auto; padding: 40px 20px;">
        <div style="background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); padding: 30px; border-radius: 16px 16px 0 0; text-align: center;">
            <h1 style="color: white; margin: 0; font-size: 24px; font-weight: 600;">Centro de Carreiras</h1>
            <p style="color: rgba(255,255,255,0.9); margin: 8px 0 0 0; font-size: 14px;">Fundo Patronos da Unicamp</p>
        </div>

        <div style="background: white; padding: 32px; border-radius: 0 0 16px 16px; box-shadow: 0 4px 6px rgba(0,0,0,0.05);">
            <h2 style="color: #1a1a1a; margin: 0 0 20px 0; font-size: 20px;">Olá, {mentor_name}!</h2>

            <p style="color: #4a4a4a; line-height: 1.6; margin: 0 0 20px 0;">
                Você recebeu uma nova solicitação de mentoria de um estudante da Unicamp.
            </p>

            <div style="background: #f8f8f8; border-radius: 12px; padding: 20px; margin: 24px 0;">
                <p style="color: #6a6a6a; font-size: 12px; text-transform: uppercase; letter-spacing: 0.5px; margin: 0 0 8px 0;">Estudante</p>
                <p style="color: #1a1a1a; font-weight: 600; margin: 0 0 4px 0; font-size: 16px;">{student_name}</p>
                <p style="color: #4a4a4a; margin: 0;">
                    <a href="mailto:{student_email}" style="color: #9B5DE5; text-decoration: none;">{student_email}</a>
                </p>
            </div>

            <div style="background: #f8f8f8; border-radius: 12px; padding: 20px; margin: 24px 0;">
                <p style="color: #6a6a6a; font-size: 12px; text-transform: uppercase; letter-spacing: 0.5px; margin: 0 0 12px 0;">Mensagem</p>
                <p style="color: #1a1a1a; line-height: 1.7; margin: 0; white-space: pre-line;">{message}</p>
            </div>

            <p style="color: #4a4a4a; line-height: 1.6; margin: 24px 0 0 0;">
                Responda diretamente a este email para entrar em contato com {student_name} e agendar sua sessão de mentoria.
            </p>
        </div>

        <div style="text-align: center; padding: 24px 0;">
            <p style="color: #9a9a9a; font-size: 12px; margin: 0;">
                Este email foi enviado pelo Centro de Carreiras do Fundo Patronos da Unicamp.
            </p>
        </div>
    </div>
</body>
</html>
"""

        return self.send_email(
            to=[mentor_email],
            subject=subject,
            html=html,
            cc=[settings.EMAIL_ADMIN_CC],
            bcc=[settings.EMAIL_ADMIN_BCC],
            reply_to=student_email,
        )

    def send_session_confirmation_to_student(
        self,
        student_name: str,
        student_email: str,
        mentor_name: str,
        mentor_company: str,
    ) -> dict:
        """
        Send the mentorship preparation email to the student after a request.

        Args:
            student_name: Student's display name
            student_email: Student's email address
            mentor_name: Mentor's display name
            mentor_company: Mentor's company

        Returns:
            dict with 'success' and 'id' or 'error'
        """
        subject = f"Prepare-se para sua mentoria com {mentor_name}"

        safe_student = html_escape(student_name or "")
        safe_mentor = html_escape(mentor_name or "")
        safe_company = html_escape(mentor_company or "")
        app_url = html_escape((settings.FRONTEND_URL or "").rstrip("/"), quote=True)

        company_html = (
            f'<p style="color: #4a4a4a; margin: 0;">{safe_company}</p>'
            if safe_company
            else ""
        )

        # (title, text, optional example) for the "Antes da mentoria" steps
        steps = [
            (
                "Conheça o mentor",
                "Leia a bio dele no Centro de Carreiras e veja o LinkedIn. Não espere que ele conte tudo: chegue já sabendo a formação, as empresas por onde passou e o que faz hoje.",
                None,
            ),
            (
                "Entenda onde ele trabalha",
                "Pesquise rapidamente a empresa e a área de atuação dele. Isso ajuda a fazer perguntas melhores sobre o dia a dia.",
                None,
            ),
            (
                "Anote suas dúvidas",
                "Registre o que despertou sua curiosidade, sempre pensando no que se aproxima da sua realidade.",
                "O que você fez na faculdade, na época de procurar estágio, que te diferenciou de outros candidatos?",
            ),
            (
                "Conecte a trajetória dele com a sua",
                "Procure pontos em comum entre o caminho dele e o que você quer seguir.",
                "Quando você soube que queria trabalhar nessa área?",
            ),
            (
                "Defina seu objetivo",
                "Escolha temas para conversar e deixe algumas perguntas prontas.",
                None,
            ),
        ]

        steps_html = ""
        for index, (title, text, example) in enumerate(steps, start=1):
            example_html = (
                f'<p style="color: #6a6a6a; font-size: 14px; font-style: italic; line-height: 1.6; margin: 8px 0 0 0; padding-left: 12px; border-left: 3px solid #9B5DE5;">Exemplo: “{example}”</p>'
                if example
                else ""
            )
            steps_html += f"""
                <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background: #f8f8f8; border-radius: 12px; margin: 0 0 12px 0;">
                    <tr>
                        <td width="64" valign="top" style="padding: 16px 0 16px 16px; width: 48px;">
                            <table role="presentation" cellpadding="0" cellspacing="0" border="0">
                                <tr>
                                    <td width="36" height="36" align="center" valign="middle" bgcolor="#FF6B35" style="width: 36px; height: 36px; background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); border-radius: 18px; color: #ffffff; font-weight: 700; font-size: 16px; line-height: 36px; text-align: center;">{index}</td>
                                </tr>
                            </table>
                        </td>
                        <td valign="top" style="padding: 16px 16px 16px 12px;">
                            <p style="color: #1a1a1a; font-weight: 700; font-size: 16px; margin: 0 0 6px 0;">{title}</p>
                            <p style="color: #4a4a4a; font-size: 15px; line-height: 1.6; margin: 0;">{text}</p>
                            {example_html}
                        </td>
                    </tr>
                </table>"""

        topics = [
            "Separe um tempo para você se apresentar (conte seu curso, ano, interesses e o que você espera da conversa) e para o mentor se apresentar também",
            "Trajetória do mentor e momentos decisivos da carreira",
            "Dia a dia e desafios da área",
            "Início de carreira, estágio e o que o mercado valoriza",
            "Currículo e LinkedIn",
            "Conversem sobre próximos passos, escutando e anotando as recomendações do mentor",
        ]
        topics_html = "".join(
            f"""
                <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin: 0 0 10px 0;">
                    <tr>
                        <td width="24" valign="top" style="width: 24px; padding: 7px 0 0 4px;">
                            <table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td width="10" height="10" bgcolor="#FF6B35" style="width: 10px; height: 10px; background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); border-radius: 5px; font-size: 1px; line-height: 1px;">&nbsp;</td></tr></table>
                        </td>
                        <td valign="top" style="color: #4a4a4a; font-size: 15px; line-height: 1.6;">{topic}</td>
                    </tr>
                </table>"""
            for topic in topics
        )

        questions = [
            "O que você faria diferente se começasse de novo?",
            "Quais são os maiores desafios da sua função?",
            "Quais hard skills e soft skills mais fazem diferença?",
            "O que você fez na graduação que mais ajudou na sua carreira?",
        ]
        questions_html = "".join(
            f"""
                    <p style="color: #1a1a1a; font-size: 15px; line-height: 1.6; margin: 0 0 10px 0; padding: 12px 14px; background: #ffffff; border-radius: 8px; border-left: 4px solid #FF6B35;">{question}</p>"""
            for question in questions
        )

        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif; background-color: #f5f5f5;">
    <div style="max-width: 600px; margin: 0 auto; padding: 40px 20px;">
        <div style="background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); padding: 30px; border-radius: 16px 16px 0 0; text-align: center;">
            <h1 style="color: white; margin: 0; font-size: 24px; font-weight: 600;">Centro de Carreiras</h1>
            <p style="color: rgba(255,255,255,0.9); margin: 8px 0 0 0; font-size: 14px;">Fundo Patronos da Unicamp</p>
        </div>

        <div style="background: white; padding: 32px; border-radius: 0 0 16px 16px; box-shadow: 0 4px 6px rgba(0,0,0,0.05);">
            <h2 style="color: #1a1a1a; margin: 0 0 20px 0; font-size: 20px;">Olá, {safe_student}! Tudo bem?</h2>

            <p style="color: #4a4a4a; line-height: 1.6; margin: 0 0 20px 0;">
                Sua mentoria com <strong>{safe_mentor}</strong> foi solicitada, e um dos próximos passos é se preparar para ela. A mentoria é um espaço para tirar dúvidas, pedir conselhos e conhecer de perto a trajetória do mentor.
            </p>

            <div style="background: #f8f8f8; border-radius: 12px; padding: 20px; margin: 24px 0;">
                <p style="color: #6a6a6a; font-size: 12px; text-transform: uppercase; letter-spacing: 0.5px; margin: 0 0 8px 0;">Mentor</p>
                <p style="color: #1a1a1a; font-weight: 600; margin: 0 0 4px 0; font-size: 16px;">{safe_mentor}</p>
                {company_html}
            </div>

            <p style="color: #4a4a4a; line-height: 1.6; margin: 0 0 28px 0;">
                Você tem liberdade para usar esse tempo como achar melhor. Mas quem chega com um norte aproveita muito mais, então separamos algumas dicas:
            </p>

            <h3 style="color: #1a1a1a; margin: 0 0 4px 0; font-size: 18px;">Antes da mentoria</h3>
            <div style="width: 48px; height: 4px; background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); border-radius: 2px; margin: 0 0 16px 0;"></div>
            {steps_html}

            <h3 style="color: #1a1a1a; margin: 32px 0 4px 0; font-size: 18px;">Sugestões de temas para conversar</h3>
            <div style="width: 48px; height: 4px; background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); border-radius: 2px; margin: 0 0 16px 0;"></div>
            {topics_html}

            <h3 style="color: #1a1a1a; margin: 32px 0 4px 0; font-size: 18px;">Perguntas de exemplo</h3>
            <div style="width: 48px; height: 4px; background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); border-radius: 2px; margin: 0 0 16px 0;"></div>
            <div style="background: linear-gradient(135deg, rgba(255,107,53,0.1) 0%, rgba(155,93,229,0.1) 100%); border-radius: 12px; padding: 20px;">
                <p style="color: #4a4a4a; font-size: 14px; line-height: 1.6; margin: 0 0 14px 0;">
                    Separamos alguns exemplos de perguntas para te inspirar: fique à vontade para criar suas próprias perguntas sobre o que fizer mais sentido para você.
                </p>
                {questions_html}
            </div>

            <div style="text-align: center; margin: 32px 0;">
                <a href="{app_url}" style="display: inline-block; background: #FF6B35; background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); color: white; text-decoration: none; padding: 14px 32px; border-radius: 8px; font-weight: 600; font-size: 16px;">
                    Acessar o Centro de Carreiras
                </a>
            </div>

            <p style="color: #4a4a4a; line-height: 1.6; margin: 0 0 20px 0;">
                Esperamos que você tenha uma ótima experiência!
            </p>
            <p style="color: #4a4a4a; line-height: 1.6; margin: 0;">
                Atenciosamente,<br>
                <strong style="color: #1a1a1a;">Equipe do Centro de Carreiras</strong><br>
                Fundo Patrimonial Patronos
            </p>
        </div>

        <div style="text-align: center; padding: 24px 0;">
            <p style="color: #9a9a9a; font-size: 12px; margin: 0;">
                Este email foi enviado pelo Centro de Carreiras do Fundo Patronos da Unicamp.
            </p>
        </div>
    </div>
</body>
</html>
"""

        return self.send_email(
            to=[student_email],
            subject=subject,
            html=html,
            bcc=[settings.EMAIL_ADMIN_BCC],
        )


    def send_verification_email(
        self,
        user_name: str,
        user_email: str,
        verification_url: str,
    ) -> dict:
        """
        Send email verification link to user.

        Args:
            user_name: User's display name
            user_email: User's email address
            verification_url: The verification URL with token

        Returns:
            dict with 'success' and 'id' or 'error'
        """
        subject = "Centro de Carreiras - Verifique seu email"

        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif; background-color: #f5f5f5;">
    <div style="max-width: 600px; margin: 0 auto; padding: 40px 20px;">
        <div style="background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); padding: 30px; border-radius: 16px 16px 0 0; text-align: center;">
            <h1 style="color: white; margin: 0; font-size: 24px; font-weight: 600;">Centro de Carreiras</h1>
            <p style="color: rgba(255,255,255,0.9); margin: 8px 0 0 0; font-size: 14px;">Fundo Patronos da Unicamp</p>
        </div>

        <div style="background: white; padding: 32px; border-radius: 0 0 16px 16px; box-shadow: 0 4px 6px rgba(0,0,0,0.05);">
            <h2 style="color: #1a1a1a; margin: 0 0 20px 0; font-size: 20px;">Olá, {user_name}!</h2>

            <p style="color: #4a4a4a; line-height: 1.6; margin: 0 0 20px 0;">
                Obrigado por se cadastrar no Centro de Carreiras. Para ativar sua conta, clique no botão abaixo para verificar seu email.
            </p>

            <div style="text-align: center; margin: 32px 0;">
                <a href="{verification_url}" style="display: inline-block; background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); color: white; text-decoration: none; padding: 14px 32px; border-radius: 8px; font-weight: 600; font-size: 16px;">
                    Verificar Email
                </a>
            </div>

            <p style="color: #6a6a6a; line-height: 1.6; margin: 24px 0 0 0; font-size: 14px;">
                Se você não conseguir clicar no botão, copie e cole o link abaixo no seu navegador:
            </p>
            <p style="color: #9B5DE5; line-height: 1.6; margin: 8px 0 0 0; font-size: 13px; word-break: break-all;">
                {verification_url}
            </p>

            <div style="background: #f8f8f8; border-radius: 12px; padding: 16px; margin: 24px 0 0 0;">
                <p style="color: #6a6a6a; font-size: 13px; margin: 0; line-height: 1.6;">
                    <strong>Importante:</strong> Este link expira em 24 horas. Se você não solicitou esta verificação, pode ignorar este email com segurança.
                </p>
            </div>
        </div>

        <div style="text-align: center; padding: 24px 0;">
            <p style="color: #9a9a9a; font-size: 12px; margin: 0;">
                Este email foi enviado pelo Centro de Carreiras do Fundo Patronos da Unicamp.
            </p>
        </div>
    </div>
</body>
</html>
"""

        return self.send_email(
            to=[user_email],
            subject=subject,
            html=html,
        )

    def send_feedback_request_to_student(
        self,
        student_name: str,
        student_email: str,
        mentor_name: str,
        feedback_url: str,
    ) -> dict:
        """
        Send feedback request email to student after a session.

        Args:
            student_name: Student's display name
            student_email: Student's email address
            mentor_name: Mentor's display name
            feedback_url: URL with token to access feedback form

        Returns:
            dict with 'success' and 'id' or 'error'
        """
        subject = f"Centro de Carreiras - Como foi sua mentoria com {mentor_name}?"

        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif; background-color: #f5f5f5;">
    <div style="max-width: 600px; margin: 0 auto; padding: 40px 20px;">
        <div style="background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); padding: 30px; border-radius: 16px 16px 0 0; text-align: center;">
            <h1 style="color: white; margin: 0; font-size: 24px; font-weight: 600;">Centro de Carreiras</h1>
            <p style="color: rgba(255,255,255,0.9); margin: 8px 0 0 0; font-size: 14px;">Fundo Patronos da Unicamp</p>
        </div>

        <div style="background: white; padding: 32px; border-radius: 0 0 16px 16px; box-shadow: 0 4px 6px rgba(0,0,0,0.05);">
            <h2 style="color: #1a1a1a; margin: 0 0 20px 0; font-size: 20px;">Olá, {student_name}!</h2>

            <p style="color: #4a4a4a; line-height: 1.6; margin: 0 0 20px 0;">
                Há alguns dias você solicitou uma mentoria com <strong>{mentor_name}</strong>. Gostaríamos de saber como foi sua experiência!
            </p>

            <p style="color: #4a4a4a; line-height: 1.6; margin: 0 0 24px 0;">
                Seu feedback é muito importante para melhorarmos o programa de mentorias do Centro de Carreiras.
            </p>

            <div style="text-align: center; margin: 32px 0;">
                <a href="{feedback_url}" style="display: inline-block; background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); color: white; text-decoration: none; padding: 14px 32px; border-radius: 8px; font-weight: 600; font-size: 16px;">
                    Responder Feedback
                </a>
            </div>

            <div style="background: #f8f8f8; border-radius: 12px; padding: 16px; margin: 24px 0 0 0;">
                <p style="color: #6a6a6a; font-size: 13px; margin: 0; line-height: 1.6;">
                    O formulário leva menos de 1 minuto para responder e suas respostas são confidenciais - apenas a equipe Patronos terá acesso.
                </p>
            </div>
        </div>

        <div style="text-align: center; padding: 24px 0;">
            <p style="color: #9a9a9a; font-size: 12px; margin: 0;">
                Este email foi enviado pelo Centro de Carreiras do Fundo Patronos da Unicamp.
            </p>
        </div>
    </div>
</body>
</html>
"""

        return self.send_email(
            to=[student_email],
            subject=subject,
            html=html,
        )

    def send_welcome_import_email(
        self,
        user_name: str,
        user_email: str,
        password_reset_url: str,
        cc: Optional[list[str]] = None,
        bcc: Optional[list[str]] = None,
    ) -> dict:
        """
        Send welcome email to imported users with password setup link.

        Args:
            user_name: User's display name
            user_email: User's email address
            password_reset_url: Firebase password reset URL
            cc: Optional list of CC recipients
            bcc: Optional list of BCC recipients

        Returns:
            dict with 'success' and 'id' or 'error'
        """
        subject = "Centro de Carreiras - Bem-vindo! Configure sua senha"

        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif; background-color: #f5f5f5;">
    <div style="max-width: 600px; margin: 0 auto; padding: 40px 20px;">
        <div style="background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); padding: 30px; border-radius: 16px 16px 0 0; text-align: center;">
            <h1 style="color: white; margin: 0; font-size: 24px; font-weight: 600;">Centro de Carreiras</h1>
            <p style="color: rgba(255,255,255,0.9); margin: 8px 0 0 0; font-size: 14px;">Fundo Patronos da Unicamp</p>
        </div>

        <div style="background: white; padding: 32px; border-radius: 0 0 16px 16px; box-shadow: 0 4px 6px rgba(0,0,0,0.05);">
            <h2 style="color: #1a1a1a; margin: 0 0 20px 0; font-size: 20px;">Olá, {user_name}!</h2>

            <p style="color: #4a4a4a; line-height: 1.6; margin: 0 0 20px 0;">
                O <strong>Centro de Carreiras</strong> foi atualizado! Estamos com uma nova plataforma, mais moderna e com novos recursos para conectar você a mentores incríveis.
            </p>

            <p style="color: #4a4a4a; line-height: 1.6; margin: 0 0 20px 0;">
                Sua conta foi migrada automaticamente. Para acessar a nova plataforma, você precisa configurar uma nova senha clicando no botão abaixo:
            </p>

            <div style="text-align: center; margin: 32px 0;">
                <a href="{password_reset_url}" style="display: inline-block; background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); color: white; text-decoration: none; padding: 14px 32px; border-radius: 8px; font-weight: 600; font-size: 16px;">
                    Configurar Senha
                </a>
            </div>

            <div style="background: #f8f8f8; border-radius: 12px; padding: 20px; margin: 24px 0;">
                <p style="color: #6a6a6a; font-size: 12px; text-transform: uppercase; letter-spacing: 0.5px; margin: 0 0 12px 0;">O que há de novo?</p>
                <ul style="color: #4a4a4a; line-height: 1.8; margin: 0; padding-left: 20px;">
                    <li>Interface completamente redesenhada</li>
                    <li>Novos perfis de mentores</li>
                    <li>Sistema de agendamento simplificado</li>
                    <li>Melhor experiência em dispositivos móveis</li>
                </ul>
            </div>

            <p style="color: #6a6a6a; line-height: 1.6; margin: 24px 0 0 0; font-size: 14px;">
                Se você não conseguir clicar no botão, copie e cole o link abaixo no seu navegador:
            </p>
            <p style="color: #9B5DE5; line-height: 1.6; margin: 8px 0 0 0; font-size: 13px; word-break: break-all;">
                {password_reset_url}
            </p>
        </div>

        <div style="text-align: center; padding: 24px 0;">
            <p style="color: #9a9a9a; font-size: 12px; margin: 0;">
                Este email foi enviado pelo Centro de Carreiras do Fundo Patronos da Unicamp.
            </p>
        </div>
    </div>
</body>
</html>
"""

        return self.send_email(
            to=[user_email],
            subject=subject,
            html=html,
            cc=cc,
            bcc=bcc,
        )

    def send_feedback_request_to_mentor(
        self,
        mentor_name: str,
        mentor_email: str,
        student_name: str,
        feedback_url: str,
    ) -> dict:
        """
        Send feedback request email to mentor after a session.

        Args:
            mentor_name: Mentor's display name
            mentor_email: Mentor's email address
            student_name: Student's display name
            feedback_url: URL with token to access feedback form

        Returns:
            dict with 'success' and 'id' or 'error'
        """
        subject = f"Centro de Carreiras - Como foi sua mentoria com {student_name}?"

        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif; background-color: #f5f5f5;">
    <div style="max-width: 600px; margin: 0 auto; padding: 40px 20px;">
        <div style="background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); padding: 30px; border-radius: 16px 16px 0 0; text-align: center;">
            <h1 style="color: white; margin: 0; font-size: 24px; font-weight: 600;">Centro de Carreiras</h1>
            <p style="color: rgba(255,255,255,0.9); margin: 8px 0 0 0; font-size: 14px;">Fundo Patronos da Unicamp</p>
        </div>

        <div style="background: white; padding: 32px; border-radius: 0 0 16px 16px; box-shadow: 0 4px 6px rgba(0,0,0,0.05);">
            <h2 style="color: #1a1a1a; margin: 0 0 20px 0; font-size: 20px;">Olá, {mentor_name}!</h2>

            <p style="color: #4a4a4a; line-height: 1.6; margin: 0 0 20px 0;">
                Há alguns dias você recebeu uma solicitação de mentoria de <strong>{student_name}</strong>. Gostaríamos de saber como foi!
            </p>

            <p style="color: #4a4a4a; line-height: 1.6; margin: 0 0 24px 0;">
                Seu feedback é muito importante para acompanharmos o progresso do programa e apoiar nossos estudantes.
            </p>

            <div style="text-align: center; margin: 32px 0;">
                <a href="{feedback_url}" style="display: inline-block; background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); color: white; text-decoration: none; padding: 14px 32px; border-radius: 8px; font-weight: 600; font-size: 16px;">
                    Responder Feedback
                </a>
            </div>

            <div style="background: #f8f8f8; border-radius: 12px; padding: 16px; margin: 24px 0 0 0;">
                <p style="color: #6a6a6a; font-size: 13px; margin: 0; line-height: 1.6;">
                    O formulário leva menos de 1 minuto para responder e suas respostas são confidenciais - apenas a equipe Patronos terá acesso.
                </p>
            </div>
        </div>

        <div style="text-align: center; padding: 24px 0;">
            <p style="color: #9a9a9a; font-size: 12px; margin: 0;">
                Este email foi enviado pelo Centro de Carreiras do Fundo Patronos da Unicamp.
            </p>
        </div>
    </div>
</body>
</html>
"""

        return self.send_email(
            to=[mentor_email],
            subject=subject,
            html=html,
        )

    def send_password_reset_email(
        self,
        user_name: str,
        user_email: str,
        reset_url: str,
    ) -> dict:
        """
        Send password reset email to user.

        Args:
            user_name: User's display name
            user_email: User's email address
            reset_url: Firebase password reset URL

        Returns:
            dict with 'success' and 'id' or 'error'
        """
        subject = "Fundo Patronos - Redefina sua senha do Centro de Carreiras"

        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif; background-color: #f5f5f5;">
    <div style="max-width: 600px; margin: 0 auto; padding: 40px 20px;">
        <div style="background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); padding: 30px; border-radius: 16px 16px 0 0; text-align: center;">
            <h1 style="color: white; margin: 0; font-size: 24px; font-weight: 600;">Centro de Carreiras</h1>
            <p style="color: rgba(255,255,255,0.9); margin: 8px 0 0 0; font-size: 14px;">Fundo Patronos da Unicamp</p>
        </div>

        <div style="background: white; padding: 32px; border-radius: 0 0 16px 16px; box-shadow: 0 4px 6px rgba(0,0,0,0.05);">
            <h2 style="color: #1a1a1a; margin: 0 0 20px 0; font-size: 20px;">Olá, {user_name}!</h2>

            <p style="color: #4a4a4a; line-height: 1.6; margin: 0 0 20px 0;">
                Você solicitou a redefinição de senha da sua conta no Centro de Carreiras. Clique no botão abaixo para criar uma nova senha:
            </p>

            <div style="text-align: center; margin: 32px 0;">
                <a href="{reset_url}" style="display: inline-block; background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); color: white; text-decoration: none; padding: 14px 32px; border-radius: 8px; font-weight: 600; font-size: 16px;">
                    Redefinir Senha
                </a>
            </div>

            <div style="background: #f8f8f8; border-radius: 12px; padding: 16px; margin: 24px 0;">
                <p style="color: #6a6a6a; font-size: 13px; margin: 0; line-height: 1.6;">
                    <strong>Importante:</strong> Este link expira em 1 hora. Se você não solicitou esta redefinição, pode ignorar este email com segurança - sua senha permanecerá inalterada.
                </p>
            </div>

            <p style="color: #6a6a6a; line-height: 1.6; margin: 24px 0 0 0; font-size: 14px;">
                Se você não conseguir clicar no botão, copie e cole o link abaixo no seu navegador:
            </p>
            <p style="color: #9B5DE5; line-height: 1.6; margin: 8px 0 0 0; font-size: 13px; word-break: break-all;">
                {reset_url}
            </p>
        </div>

        <div style="text-align: center; padding: 24px 0;">
            <p style="color: #9a9a9a; font-size: 12px; margin: 0;">
                Este email foi enviado pelo Centro de Carreiras do Fundo Patronos da Unicamp.
            </p>
        </div>
    </div>
</body>
</html>
"""

        return self.send_email(
            to=[user_email],
            subject=subject,
            html=html,
        )

    def send_approval_confirmation_email(
        self,
        user_name: str,
        user_email: str,
        role: Literal["estudante", "mentor"],
        login_url: str,
    ) -> dict:
        """
        Send approval confirmation email to user when their account is approved.

        Args:
            user_name: User's display name
            user_email: User's email address
            role: User's role (estudante or mentor)
            login_url: URL to the login page

        Returns:
            dict with 'success' and 'id' or 'error'
        """
        subject = "Centro de Carreiras - Sua conta foi aprovada!"

        # Role-specific content
        if role == "estudante":
            role_message = "Como estudante, você agora pode explorar mentores, agendar sessões de mentoria e acessar recursos de carreira exclusivos."
            features = [
                "Explorar perfis de mentores experientes",
                "Solicitar sessões de mentoria",
                "Acessar recursos de desenvolvimento de carreira",
            ]
            extra_message = ""
        else:  # mentor
            role_message = "Como mentor, você agora pode gerenciar seu perfil e receber solicitações de mentoria de estudantes da Unicamp."
            features = [
                "Completar seu perfil de mentor",
                "Receber solicitações de mentoria de estudantes",
                "Contribuir para o desenvolvimento de futuros profissionais",
            ]
            extra_message = """
            <div style="background: #FFF3E0; border-left: 4px solid #FF6B35; border-radius: 8px; padding: 16px; margin: 24px 0;">
                <p style="color: #1a1a1a; font-weight: 600; margin: 0 0 8px 0;">Próximo passo importante</p>
                <p style="color: #4a4a4a; font-size: 14px; margin: 0; line-height: 1.6;">
                    Para aparecer na lista de mentores e receber solicitações de estudantes, complete seu perfil com sua biografia, áreas de expertise e foto. Acesse "Meu Perfil" no menu lateral após fazer login.
                </p>
            </div>
            """

        features_html = "".join(
            f'<li style="color: #4a4a4a; margin: 8px 0;">{feature}</li>'
            for feature in features
        )

        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif; background-color: #f5f5f5;">
    <div style="max-width: 600px; margin: 0 auto; padding: 40px 20px;">
        <div style="background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); padding: 30px; border-radius: 16px 16px 0 0; text-align: center;">
            <h1 style="color: white; margin: 0; font-size: 24px; font-weight: 600;">Centro de Carreiras</h1>
            <p style="color: rgba(255,255,255,0.9); margin: 8px 0 0 0; font-size: 14px;">Fundo Patronos da Unicamp</p>
        </div>

        <div style="background: white; padding: 32px; border-radius: 0 0 16px 16px; box-shadow: 0 4px 6px rgba(0,0,0,0.05);">
            <h2 style="color: #1a1a1a; margin: 0 0 20px 0; font-size: 20px;">Olá, {user_name}!</h2>

            <div style="background: linear-gradient(135deg, rgba(255,107,53,0.1) 0%, rgba(155,93,229,0.1) 100%); border-radius: 12px; padding: 20px; margin: 0 0 24px 0; text-align: center;">
                <p style="color: #1a1a1a; font-size: 18px; font-weight: 600; margin: 0;">
                    🎉 Parabéns! Sua conta foi aprovada
                </p>
            </div>

            <p style="color: #4a4a4a; line-height: 1.6; margin: 0 0 20px 0;">
                {role_message}
            </p>

            <div style="background: #f8f8f8; border-radius: 12px; padding: 20px; margin: 24px 0;">
                <p style="color: #6a6a6a; font-size: 12px; text-transform: uppercase; letter-spacing: 0.5px; margin: 0 0 12px 0;">O que você pode fazer agora</p>
                <ul style="margin: 0; padding-left: 20px; line-height: 1.8;">
                    {features_html}
                </ul>
            </div>

            {extra_message}

            <div style="text-align: center; margin: 32px 0;">
                <a href="{login_url}" style="display: inline-block; background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); color: white; text-decoration: none; padding: 14px 32px; border-radius: 8px; font-weight: 600; font-size: 16px;">
                    Acessar o Centro de Carreiras
                </a>
            </div>

            <p style="color: #6a6a6a; line-height: 1.6; margin: 24px 0 0 0; font-size: 14px;">
                Se você não conseguir clicar no botão, copie e cole o link abaixo no seu navegador:
            </p>
            <p style="color: #9B5DE5; line-height: 1.6; margin: 8px 0 0 0; font-size: 13px; word-break: break-all;">
                {login_url}
            </p>
        </div>

        <div style="text-align: center; padding: 24px 0;">
            <p style="color: #9a9a9a; font-size: 12px; margin: 0;">
                Este email foi enviado pelo Centro de Carreiras do Fundo Patronos da Unicamp.
            </p>
        </div>
    </div>
</body>
</html>
"""

        return self.send_email(
            to=[user_email],
            subject=subject,
            html=html,
            bcc=[settings.EMAIL_ADMIN_BCC],
        )


    def send_completion_feedback_request_to_student(
        self,
        student_name: str,
        student_email: str,
        mentor_name: str,
        feedback_url: str,
    ) -> dict:
        """
        Send feedback request to student when mentor marks session as completed.

        Args:
            student_name: Student's display name
            student_email: Student's email address
            mentor_name: Mentor's display name
            feedback_url: URL to the feedback form in the platform

        Returns:
            dict with 'success' and 'id' or 'error'
        """
        subject = f"Centro de Carreiras - {mentor_name} marcou a sessão como concluída"

        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif; background-color: #f5f5f5;">
    <div style="max-width: 600px; margin: 0 auto; padding: 40px 20px;">
        <div style="background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); padding: 30px; border-radius: 16px 16px 0 0; text-align: center;">
            <h1 style="color: white; margin: 0; font-size: 24px; font-weight: 600;">Centro de Carreiras</h1>
            <p style="color: rgba(255,255,255,0.9); margin: 8px 0 0 0; font-size: 14px;">Fundo Patronos da Unicamp</p>
        </div>

        <div style="background: white; padding: 32px; border-radius: 0 0 16px 16px; box-shadow: 0 4px 6px rgba(0,0,0,0.05);">
            <h2 style="color: #1a1a1a; margin: 0 0 20px 0; font-size: 20px;">Olá, {student_name}!</h2>

            <div style="background: linear-gradient(135deg, rgba(255,107,53,0.1) 0%, rgba(155,93,229,0.1) 100%); border-radius: 12px; padding: 20px; margin: 0 0 24px 0; text-align: center;">
                <p style="color: #1a1a1a; font-size: 16px; font-weight: 600; margin: 0;">
                    ✅ <strong>{mentor_name}</strong> marcou a sessão de mentoria como concluída
                </p>
            </div>

            <p style="color: #4a4a4a; line-height: 1.6; margin: 0 0 20px 0;">
                Por favor, avalie sua experiência com a sessão de mentoria. Seu feedback é muito importante para melhorarmos o programa!
            </p>

            <div style="text-align: center; margin: 32px 0;">
                <a href="{feedback_url}" style="display: inline-block; background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); color: white; text-decoration: none; padding: 14px 32px; border-radius: 8px; font-weight: 600; font-size: 16px;">
                    Avaliar Sessão
                </a>
            </div>

            <div style="background: #f8f8f8; border-radius: 12px; padding: 16px; margin: 24px 0 0 0;">
                <p style="color: #6a6a6a; font-size: 13px; margin: 0; line-height: 1.6;">
                    O formulário leva menos de 1 minuto para responder. Acesse sua conta no Centro de Carreiras para avaliar a sessão.
                </p>
            </div>
        </div>

        <div style="text-align: center; padding: 24px 0;">
            <p style="color: #9a9a9a; font-size: 12px; margin: 0;">
                Este email foi enviado pelo Centro de Carreiras do Fundo Patronos da Unicamp.
            </p>
        </div>
    </div>
</body>
</html>
"""

        return self.send_email(
            to=[student_email],
            subject=subject,
            html=html,
        )

    def send_completion_feedback_request_to_mentor(
        self,
        mentor_name: str,
        mentor_email: str,
        student_name: str,
        feedback_url: str,
    ) -> dict:
        """
        Send feedback request to mentor when student marks session as completed.

        Args:
            mentor_name: Mentor's display name
            mentor_email: Mentor's email address
            student_name: Student's display name
            feedback_url: URL to the feedback form in the platform

        Returns:
            dict with 'success' and 'id' or 'error'
        """
        subject = f"Centro de Carreiras - {student_name} marcou a sessão como concluída"

        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif; background-color: #f5f5f5;">
    <div style="max-width: 600px; margin: 0 auto; padding: 40px 20px;">
        <div style="background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); padding: 30px; border-radius: 16px 16px 0 0; text-align: center;">
            <h1 style="color: white; margin: 0; font-size: 24px; font-weight: 600;">Centro de Carreiras</h1>
            <p style="color: rgba(255,255,255,0.9); margin: 8px 0 0 0; font-size: 14px;">Fundo Patronos da Unicamp</p>
        </div>

        <div style="background: white; padding: 32px; border-radius: 0 0 16px 16px; box-shadow: 0 4px 6px rgba(0,0,0,0.05);">
            <h2 style="color: #1a1a1a; margin: 0 0 20px 0; font-size: 20px;">Olá, {mentor_name}!</h2>

            <div style="background: linear-gradient(135deg, rgba(255,107,53,0.1) 0%, rgba(155,93,229,0.1) 100%); border-radius: 12px; padding: 20px; margin: 0 0 24px 0; text-align: center;">
                <p style="color: #1a1a1a; font-size: 16px; font-weight: 600; margin: 0;">
                    ✅ O estudante <strong>{student_name}</strong> marcou a sessão de mentoria como concluída
                </p>
            </div>

            <p style="color: #4a4a4a; line-height: 1.6; margin: 0 0 20px 0;">
                Por favor, avalie sua experiência com a sessão de mentoria. Seu feedback é muito importante para acompanharmos o progresso do programa!
            </p>

            <div style="text-align: center; margin: 32px 0;">
                <a href="{feedback_url}" style="display: inline-block; background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); color: white; text-decoration: none; padding: 14px 32px; border-radius: 8px; font-weight: 600; font-size: 16px;">
                    Avaliar Sessão
                </a>
            </div>

            <div style="background: #f8f8f8; border-radius: 12px; padding: 16px; margin: 24px 0 0 0;">
                <p style="color: #6a6a6a; font-size: 13px; margin: 0; line-height: 1.6;">
                    O formulário leva menos de 1 minuto para responder. Acesse sua conta no Centro de Carreiras para avaliar a sessão.
                </p>
            </div>
        </div>

        <div style="text-align: center; padding: 24px 0;">
            <p style="color: #9a9a9a; font-size: 12px; margin: 0;">
                Este email foi enviado pelo Centro de Carreiras do Fundo Patronos da Unicamp.
            </p>
        </div>
    </div>
</body>
</html>
"""

        return self.send_email(
            to=[mentor_email],
            subject=subject,
            html=html,
        )


    def send_admin_pending_user_notification(
        self,
        user_name: str,
        user_email: str,
        role: Literal["estudante", "mentor"],
        admin_url: str,
        company: Optional[str] = None,
        title: Optional[str] = None,
    ) -> dict:
        """
        Send notification to admins when a new user registers and needs approval.

        Args:
            user_name: User's display name
            user_email: User's email address
            role: User's role (estudante or mentor)
            admin_url: URL to the admin approvals page
            company: Mentor's company (optional, for mentors)
            title: Mentor's job title (optional, for mentors)

        Returns:
            dict with 'success' and 'id' or 'error'
        """
        role_display = "Estudante" if role == "estudante" else "Mentor"
        subject = f"Centro de Carreiras - Novo {role_display.lower()} aguardando aprovação"

        # Build mentor info section if applicable
        mentor_info = ""
        if role == "mentor" and (company or title):
            mentor_info = f"""
            <div style="background: #f8f8f8; border-radius: 12px; padding: 20px; margin: 16px 0;">
                <p style="color: #6a6a6a; font-size: 12px; text-transform: uppercase; letter-spacing: 0.5px; margin: 0 0 8px 0;">Informações Profissionais</p>
                <p style="color: #1a1a1a; margin: 0;">
                    {f'<strong>Cargo:</strong> {title}<br/>' if title else ''}
                    {f'<strong>Empresa:</strong> {company}' if company else ''}
                </p>
            </div>
            """

        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif; background-color: #f5f5f5;">
    <div style="max-width: 600px; margin: 0 auto; padding: 40px 20px;">
        <div style="background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); padding: 30px; border-radius: 16px 16px 0 0; text-align: center;">
            <h1 style="color: white; margin: 0; font-size: 24px; font-weight: 600;">Centro de Carreiras</h1>
            <p style="color: rgba(255,255,255,0.9); margin: 8px 0 0 0; font-size: 14px;">Fundo Patronos da Unicamp</p>
        </div>

        <div style="background: white; padding: 32px; border-radius: 0 0 16px 16px; box-shadow: 0 4px 6px rgba(0,0,0,0.05);">
            <div style="background: #FFF3E0; border-left: 4px solid #FF6B35; border-radius: 8px; padding: 16px; margin: 0 0 24px 0;">
                <p style="color: #1a1a1a; font-weight: 600; margin: 0;">
                    🔔 Novo cadastro aguardando aprovação
                </p>
            </div>

            <p style="color: #4a4a4a; line-height: 1.6; margin: 0 0 20px 0;">
                Um novo usuário se cadastrou no Centro de Carreiras e precisa de aprovação manual.
            </p>

            <div style="background: #f8f8f8; border-radius: 12px; padding: 20px; margin: 16px 0;">
                <p style="color: #6a6a6a; font-size: 12px; text-transform: uppercase; letter-spacing: 0.5px; margin: 0 0 8px 0;">Novo Usuário</p>
                <p style="color: #1a1a1a; font-weight: 600; margin: 0 0 4px 0; font-size: 16px;">{user_name}</p>
                <p style="color: #4a4a4a; margin: 0 0 8px 0;">
                    <a href="mailto:{user_email}" style="color: #9B5DE5; text-decoration: none;">{user_email}</a>
                </p>
                <span style="display: inline-block; background: {'#E3F2FD' if role == 'estudante' else '#E8F5E9'}; color: {'#1976D2' if role == 'estudante' else '#388E3C'}; padding: 4px 12px; border-radius: 12px; font-size: 13px; font-weight: 500;">
                    {role_display}
                </span>
            </div>

            {mentor_info}

            <div style="text-align: center; margin: 32px 0;">
                <a href="{admin_url}" style="display: inline-block; background: linear-gradient(135deg, #FF6B35 0%, #9B5DE5 100%); color: white; text-decoration: none; padding: 14px 32px; border-radius: 8px; font-weight: 600; font-size: 16px;">
                    Revisar Cadastro
                </a>
            </div>

            <div style="background: #f8f8f8; border-radius: 12px; padding: 16px; margin: 24px 0 0 0;">
                <p style="color: #6a6a6a; font-size: 13px; margin: 0; line-height: 1.6;">
                    Acesse o painel administrativo para aprovar ou rejeitar este cadastro.
                </p>
            </div>
        </div>

        <div style="text-align: center; padding: 24px 0;">
            <p style="color: #9a9a9a; font-size: 12px; margin: 0;">
                Este email foi enviado pelo Centro de Carreiras do Fundo Patronos da Unicamp.
            </p>
        </div>
    </div>
</body>
</html>
"""

        # Send to all admin emails
        admin_emails = [
            "matheus.gomes@patronos.org",
            "gabriel.aquino@patronos.org",
            "gustavo.beltrami@patronos.org",
        ]

        return self.send_email(
            to=admin_emails,
            subject=subject,
            html=html,
        )


# Singleton instance
email_service = EmailService()
