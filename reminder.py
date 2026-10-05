import os
import json
import urllib.request
from datetime import datetime, timezone, timedelta

# ================= 配置区 =================

# 1. 你的服务列表 (格式: MM-DD)
SERVICES = [
    {"name": "Lyb Renewal", "expiry": "05-27"},
    {"name": "DigitalPlat, sryze, de5, isroot.in Renewal", "expiry": "07-18"},
    {"name": "S-Digital Renewal", "expiry": "07-28"},
    {"name": "S-Digital Renewal", "expiry": "01-28"},
    {"name": "I-Server Renewal", "expiry": "09-10"},
    {"name": "I-Server Renewal", "expiry": "03-10"},
    {"name": "A-Zon Renewal", "expiry": "01-08"},
    {"name": "A-Zon Renewal", "expiry": "02-08"},
    {"name": "A-Zon Renewal", "expiry": "03-08"},
    {"name": "A-Zon Renewal", "expiry": "04-08"},
    {"name": "A-Zon Renewal", "expiry": "05-08"},
    {"name": "A-Zon Renewal", "expiry": "06-08"},
    {"name": "A-Zon Renewal", "expiry": "07-08"},
    {"name": "A-Zon Renewal", "expiry": "08-08"},
    {"name": "A-Zon Renewal", "expiry": "09-08"},
    {"name": "A-Zon Renewal", "expiry": "10-08"},
    {"name": "A-Zon Renewal", "expiry": "11-08"},
    {"name": "A-Zon Renewal", "expiry": "12-08"},
    {"name": "PageCrawl, HetrixTools", "expiry": "01-03"},
    {"name": "PageCrawl, HetrixTools", "expiry": "04-03"},
    {"name": "PageCrawl, HetrixTools", "expiry": "07-03"},
    {"name": "PageCrawl, HetrixTools", "expiry": "10-03"},
    {"name": "data.bls.gov/registrationEngine", "expiry": "06-11"},
]

# 2. 提前几天提醒？ (例如设为 [1, 3] 表示提前3天发一封，提前1天再发一封)
REMIND_DAYS_BEFORE = [1, 3, 5, 7, 9] 

# ==========================================

def main():
    print("  [Init] 正在启动年度续费提醒脚本...")

    # 1. 获取当前北京时间 (UTC+8)
    bj_tz = timezone(timedelta(hours=8))
    bj_time = datetime.now(bj_tz)
    today_date = bj_time.date()
    current_year = bj_time.year
    date_str = bj_time.strftime('%Y-%m-%d')
    time_str = bj_time.strftime('%H:%M:%S')
    print(f"  [Time] 当前北京时间: {date_str} {time_str}")

    # 2. 筛选今天需要提醒的服务
    services_to_remind = []
    
    for svc in SERVICES:
        # 拼接今年的年份 (例如: 2024-06-05)
        expiry_str = f"{current_year}-{svc['expiry']}"
        try:
            expiry_date = datetime.strptime(expiry_str, '%Y-%m-%d').date()
        except ValueError:
            print(f"  [Error] 日期格式错误: {svc['expiry']}，跳过该服务。")
            continue
        
        # 计算距离过期还有几天
        delta_days = (expiry_date - today_date).days
        
        # 如果今年已经过了，按明年的日期算
        if delta_days < 0:
            expiry_date = expiry_date.replace(year=current_year + 1)
            delta_days = (expiry_date - today_date).days

        # 判断是否在我们需要提醒的“提前天数”内
        if delta_days in REMIND_DAYS_BEFORE:
            services_to_remind.append({
                "name": svc["name"],
                "expiry": svc["expiry"],
                "days_left": delta_days
            })
            print(f"  [Match] 匹配到服务: {svc['name']} (还剩 {delta_days} 天过期)")

    # 3. 如果今天没有需要提醒的服务，直接退出
    if not services_to_remind:
        print(f"  [{time_str}] No services require reminder today.")
        return

    # 4. 读取环境变量中的机密信息
    print("  [Config] 正在加载环境变量...")
    api_key = os.getenv('BREVO_API_KEY')
    mail_from = os.getenv('MAIL_FROM')
    mail_to = os.getenv('MAIL_TO')

    if not all([api_key, mail_from, mail_to]):
        print("  [Error] 环境变量缺失！请检查 Secrets。")
        exit(1)

    # 5. 动态生成美观的 HTML 邮件内容
    subject = f"🔔 Renewal Reminder - {date_str}"
    print(f"  [Email] 准备发送邮件: {subject}")

    # 生成服务列表的 HTML 区块
    alerts_html = ""
    for svc in services_to_remind:
        alerts_html += f"""
        <div style="background-color: #fef3c7; border-left: 5px solid #f59e0b; padding: 20px; margin: 15px 0; border-radius: 4px;">
            <p style="margin: 0; color: #92400e; font-weight: 500; font-size: 17px;">
                Your <strong>{svc['name']}</strong> expires on {svc['expiry']} 
                <span style="color:#b45309; font-size: 14px;">(in {svc['days_left']} days)</span> - Renew to continue.
            </p>
        </div>
        """

        html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
    </head>
    <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #f4f7f6; padding: 20px 16px; margin: 0; width: 100%; box-sizing: border-box;">
        <div style="max-width: 600px; margin: 0 auto; background-color: #ffffff; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 15px rgba(0,0,0,0.05);">
            
            <div style="background-color: #10b981; background-image: linear-gradient(135deg, #10b981 0%, #14b8a6 50%, #06b6d4 100%); padding: 25px; text-align: center;">
                <h2 style="color: #ffffff; margin: 0; font-size: 22px; font-weight: 600; letter-spacing: 0.5px;">🌿 RENEWAL REMINDER</h2>
            </div>
            
            <div style="padding: 40px 20px; color: #333333; line-height: 1.6; font-size: 16px;">
                <p style="margin-top: 0;">Dear Mr. Sun,</p>
                
                {alerts_html}
                
                <p style="margin-bottom: 0; margin-top: 30px;">Best regards,</p>
            </div>
            
            <div style="background-color: #f8fafc; padding: 15px; text-align: center; border-top: 1px solid #e2e8f0;">
                <p style="margin: 0; color: #64748b; font-size: 12px;">This is a secure automated alert generated via GitHub CI.</p>
            </div>
        </div>
    </body>
    </html>
    """

    # 6. 构建并发送 Brevo API 请求
    url = "https://api.brevo.com/v3/smtp/email"
    headers = {
        "accept": "application/json",
        "api-key": api_key,
        "content-type": "application/json"
    }
    payload = {
        "sender": {"name": "Alert", "email": mail_from},
        "to": [{"email": mail_to}],
        "subject": subject,
        "htmlContent": html_content
    }

    print("  [Network] 正在向 Brevo API 发送请求...")
    req = urllib.request.Request(
        url, 
        data=json.dumps(payload).encode('utf-8'), 
        headers=headers, 
        method='POST'
    )

    try:
        with urllib.request.urlopen(req) as response:
            if response.status in [200, 201, 202]:
                print(f"  [Success] 邮件发送成功！")
            else:
                print(f"  [Warning] 请求可能未成功，HTTP 状态码: {response.status}")
    except urllib.error.HTTPError as e:
        print(f"  [Error] API 请求失败！状态码: {e.code}, 错误信息: {e.read().decode('utf-8')}")
        exit(1)

    print("  [Done] 脚本运行完毕。")

if __name__ == "__main__":
    main()
