import asyncio
import json
import os
from mcp.server import Server
from mcp.types import Tool, TextContent
from gmail_fetcher import get_emails_from_sender, send_email_with_attachment
from pdf_generator import create_pdf_from_text 


# MCP Server oluştur
app = Server("gmail-summarizer")

@app.list_tools()
async def list_tools() -> list[Tool]:
    """MCP araçlarını listele"""
    return [
        Tool(
            name="get_emails_from_sender",
            description="Belirli bir email adresinden gelen mailleri getirir.",
            inputSchema={
                "type": "object",
                "properties": {
                    "sender_email": {
                        "type": "string",
                        "description": "Mail adresi"
                    },
                    "max_results": {
                        "type": "number",
                        "description": "Maksimum mail sayısı",
                        "default": 10
                    }
                },
                "required": ["sender_email"]
            }
        ),
        Tool(
            name="send_email_with_attachment",
            description="Email gönderir (opsiyonel dosya eki ile).",
            inputSchema={
                "type": "object",
                "properties": {
                    "to_email": {"type": "string"},
                    "subject": {"type": "string"},
                    "body": {"type": "string"},
                    "attachment_path": {"type": "string"}
                },
                "required": ["to_email", "subject", "body"]
            }
        ),
        Tool(
            name="create_and_send_pdf",
            description="Metin içeriğini PDF'e dönüştürür ve email ile gönderir. Ödev, rapor veya doküman göndermek için kullanılır.",
            inputSchema={
                "type": "object",
                "properties": {
                    "content": {
                        "type": "string",
                        "description": "PDF'e dönüştürülecek metin içeriği"
                    },
                    "to_email": {
                        "type": "string",
                        "description": "Alıcı email adresi"
                    },
                    "subject": {
                        "type": "string",
                        "description": "Email konusu"
                    },
                    "pdf_title": {
                        "type": "string",
                        "description": "PDF başlığı ve dosya adı",
                        "default": "Belge"
                    },
                    "email_body": {
                        "type": "string",
                        "description": "Email içeriği (PDF hakkında açıklama)",
                        "default": "Ekteki PDF dosyasını inceleyebilirsiniz."
                    }
                },
                "required": ["content", "to_email", "subject"]
            }
        )
    ]
@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Araç çağrılarını işle"""
    
    if name == "get_emails_from_sender":
        sender_email = arguments.get("sender_email")
        max_results = arguments.get("max_results", 10)
        
        emails = await asyncio.to_thread(
            get_emails_from_sender, 
            sender_email, 
            max_results
        )
        
        if not emails:
            return [TextContent(
                type="text",
                text=f"Bu adresten mail bulunamadı: {sender_email}"
            )]
        
        result = f"{sender_email} adresinden {len(emails)} mail bulundu:\n\n"
        
        for i, email in enumerate(emails, 1):
            result += f"--- Mail {i} ---\n"
            result += f"Konu: {email['subject']}\n"
            result += f"İçerik: {email['body'][:300]}...\n\n"
        
        return [TextContent(type="text", text=result)]
    
    elif name == "send_email_with_attachment":
        to_email = arguments.get("to_email")
        subject = arguments.get("subject")
        body = arguments.get("body")
        attachment_path = arguments.get("attachment_path")
        
        result = await asyncio.to_thread(
            send_email_with_attachment,
            to_email, subject, body, attachment_path
        )
        
        if result['success']:
            response = f"✅ Mail gönderildi!\nAlıcı: {to_email}\nKonu: {subject}"
        else:
            response = f"❌ Hata: {result['error']}"
        
        return [TextContent(type="text", text=response)]
    
    elif name == "create_and_send_pdf":
        content = arguments.get("content")
        to_email = arguments.get("to_email")
        subject = arguments.get("subject")
        pdf_title = arguments.get("pdf_title", "Belge")
        email_body = arguments.get("email_body", "Ekteki PDF dosyasını inceleyebilirsiniz.")
        
        try:
            # PDF oluştur
            filename = f"{pdf_title.replace(' ', '_')}.pdf"
            
            pdf_path = await asyncio.to_thread(
                create_pdf_from_text,
                content,
                filename,
                pdf_title
            )
            
            # Email gönder
            result = await asyncio.to_thread(
                send_email_with_attachment,
                to_email,
                subject,
                email_body,
                pdf_path
            )
            
            if result['success']:
                response = f"✅ PDF oluşturuldu ve email gönderildi!\n"
                response += f"📄 PDF: {os.path.basename(pdf_path)}\n"
                response += f"📧 Alıcı: {to_email}\n"
                response += f"📝 Konu: {subject}\n"
                response += f"🆔 Message ID: {result['message_id']}"
            else:
                response = f"❌ Email gönderilemedi!\nHata: {result['error']}"
            
            return [TextContent(type="text", text=response)]
            
        except Exception as e:
            return [TextContent(
                type="text",
                text=f"❌ PDF oluşturulurken hata: {str(e)}"
            )]
    
    raise ValueError(f"Bilinmeyen araç: {name}")

async def main():
    """Sunucuyu başlat"""
    from mcp.server.stdio import stdio_server
    
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )

if __name__ == "__main__":
    asyncio.run(main())