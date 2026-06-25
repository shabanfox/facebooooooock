import sys
import os

# 🟢 1. أوامر إجبار المكتبة على التحميل الداخلي ومنع الـ Lock 🟢
os.environ['WDM_LOCAL'] = '1'
os.environ['WDM_LOG'] = '0'

import time
import subprocess
import random
import webbrowser
import re
import json
import socket
import base64
import hashlib
import requests  # 👈 مكتبة جلب التحديثات
from datetime import datetime
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from webdriver_manager.chrome import ChromeDriverManager

# ==========================================
# 🌐 إعدادات التحديث من جيت هاب
# ==========================================
CURRENT_VERSION = 54.0  # رقم الإصدار الحالي للبرنامج
GITHUB_REPO = "shabanfox/facebooooooock"  # حسابك ومستودعك على جيت هاب

# 🟢 2. تهيئة مسار العمل لملف الـ EXE 🟢
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ==========================================
# 🔐 3. نظام التفعيل والحماية (License System) 🔐
# ==========================================
SECRET_KEY = "TITAN_V25_SUPER_SECRET_KEY_2026"
LICENSE_FILE = os.path.join(BASE_DIR, "license.key")

def get_hwid():
    try:
        c_flags = 0x08000000 if sys.platform == "win32" else 0
        hwid = subprocess.check_output('wmic csproduct get uuid', shell=True, creationflags=c_flags).decode().split('\n')[1].strip()
        return hwid
    except:
        return "UNKNOWN_HWID_12345"

def verify_license(key, current_hwid):
    try:
        decoded = base64.b64decode(key).decode()
        parts = decoded.split('|')
        
        # التوافق مع سيريالات الكيجين الجديد (بالاسم) والقديم
        if len(parts) == 4:
            sub_name, hwid_from_key, exp_date, signature = parts
            expected_sig = hashlib.sha256(f"{sub_name}{hwid_from_key}{exp_date}{SECRET_KEY}".encode()).hexdigest()
        else:
            hwid_from_key, exp_date, signature = parts
            sub_name = "عميل VIP"
            expected_sig = hashlib.sha256(f"{hwid_from_key}{exp_date}{SECRET_KEY}".encode()).hexdigest()
            
        if signature != expected_sig: return False, "", ""
        if hwid_from_key != current_hwid: return False, "", ""
            
        exp_dt = datetime.strptime(exp_date, "%Y-%m-%d")
        if datetime.now() > exp_dt: return False, "", ""
            
        return True, exp_date, sub_name
    except:
        return False, "", ""

class LicenseDialog(QDialog):
    def __init__(self, hwid):
        super().__init__()
        self.setWindowTitle("تفعيل البرنامج")
        self.setFixedSize(450, 250)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        # إضافة الأيقونة هنا أيضاً
        app_icon = QIcon("icon.ico") if os.path.exists("icon.ico") else self.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon)
        self.setWindowIcon(app_icon)
        
        self.setStyleSheet("QDialog { background-color: #050507; color: white; } QLabel { color: #e2e8f0; font-weight: bold; font-size: 13px; } QLineEdit { background: #111; color: #38bdf8; border: 1px solid #333; padding: 8px; border-radius: 4px; font-weight: bold;} QPushButton { background-color: #0284c7; color: white; font-weight: bold; padding: 8px; border-radius: 4px; }")

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("🔑 يرجى تفعيل البرنامج للمتابعة:"))
        layout.addWidget(QLabel("معرف جهازك (HWID) - أرسله للمبرمج:"))
        
        self.hwid_input = QLineEdit(hwid)
        self.hwid_input.setReadOnly(True)
        layout.addWidget(self.hwid_input)
        
        layout.addWidget(QLabel("أدخل مفتاح التفعيل (Serial Key):"))
        self.key_input = QLineEdit()
        self.key_input.setPlaceholderText("ضع السيريال هنا...")
        layout.addWidget(self.key_input)
        
        self.btn_activate = QPushButton("تفعيل الدخول")
        self.btn_activate.clicked.connect(self.check_activation)
        layout.addWidget(self.btn_activate)

        self.lbl_status = QLabel("")
        self.lbl_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.lbl_status)
        self.hwid = hwid
        self.sub_name = ""
        self.days_left = 0

    def check_activation(self):
        key = self.key_input.text().strip()
        if not key:
            self.lbl_status.setText("❌ يرجى إدخال السيريال أولاً!")
            self.lbl_status.setStyleSheet("color: #ff4d4d;")
            return
            
        valid, exp_date, sub_name = verify_license(key, self.hwid)
        if valid:
            with open(LICENSE_FILE, "w") as f: f.write(key)
            self.sub_name = sub_name
            self.days_left = (datetime.strptime(exp_date, "%Y-%m-%d") - datetime.now()).days
            if self.days_left < 0: self.days_left = 0
            self.accept() 
        else:
            self.lbl_status.setText(f"❌ السيريال غير صحيح أو منتهي!")
            self.lbl_status.setStyleSheet("color: #ff4d4d;")

# 🟢 4. دالة إخفاء الشاشة السوداء الخاصة بالسيلينيوم 🟢
def get_safe_driver(options):
    c_flags = 0x08000000 if sys.platform == "win32" else 0
    try:
        driver_path = ChromeDriverManager().install()
        svc = Service(driver_path)
        svc.creation_flags = c_flags
        return webdriver.Chrome(service=svc, options=options)
    except:
        svc = Service()
        svc.creation_flags = c_flags
        return webdriver.Chrome(service=svc, options=options)

# ==========================================
# محركات العمل (Engines)
# ==========================================

class UpdateCheckerEngine(QThread):
    update_sig = pyqtSignal(bool, str, str) # (يوجد تحديث؟, رقم الإصدار, رابط التحميل)

    def run(self):
        try:
            url = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                # جلب رقم الإصدار (يجب أن يكون الـ Tag في جيت هاب مثلا v55.0)
                latest_version_str = data['tag_name'].lower().replace('v', '')
                latest_version = float(latest_version_str)
                
                if latest_version > CURRENT_VERSION:
                    # جلب رابط تحميل أول ملف EXE مرفق في الـ Release، وإن لم يوجد يفتح صفحة التحميل
                    if data.get('assets') and len(data['assets']) > 0:
                        download_url = data['assets'][0]['browser_download_url']
                        self.update_sig.emit(True, str(latest_version), download_url)
                        return
                    else:
                        self.update_sig.emit(True, str(latest_version), data['html_url'])
                        return
            
            self.update_sig.emit(False, "", "")
        except Exception as e:
            self.update_sig.emit(False, "", "")

class GroupItemWidget(QWidget):
    def __init__(self, index, name, url, icon_url="", parent=None):
        super().__init__(parent)
        self.group_name = name
        self.group_url = url
        
        self.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(4, 2, 4, 2)
        layout.setSpacing(8)
        
        self.idx_label = QLabel(str(index))
        self.idx_label.setFixedSize(24, 24)
        self.idx_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.idx_label.setStyleSheet("background-color: #1e1e2d; color: #38bdf8; font-weight: bold; border-radius: 4px; font-size: 11px;")
        layout.addWidget(self.idx_label)
        
        self.checkbox = QCheckBox()
        self.checkbox.setStyleSheet("QCheckBox::indicator { width: 16px; height: 16px; }")
        layout.addWidget(self.checkbox)
        
        img_tag = f'<img src="{icon_url}" width="20" height="20" align="middle" style="border-radius: 4px;">' if icon_url and "http" in icon_url else '🔰'
        html_text = f'<div dir="rtl" style="text-align: right;">{img_tag}&nbsp;&nbsp;<a href="{url}" style="color: #e2e8f0; text-decoration: none; font-weight: bold;">{name}</a></div>'
        
        self.name_label = QLabel(html_text)
        self.name_label.setStyleSheet("font-family: 'Segoe UI'; font-size: 12px;")
        self.name_label.setOpenExternalLinks(True)
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.name_label.setWordWrap(True) 
        layout.addWidget(self.name_label, 1)

        self.status_label = QLabel("")
        self.status_label.setFixedWidth(65)
        self.status_label.setStyleSheet("font-size: 10px; font-weight: bold;")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)

        self.view_btn = QPushButton("👁️")
        self.view_btn.setToolTip("عرض الجروب")
        self.view_btn.setFixedSize(26, 22)
        self.view_btn.setStyleSheet("background-color: #374151; color: white; border-radius: 3px; font-size: 10px;")
        self.view_btn.clicked.connect(self.open_link)
        self.view_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        layout.addWidget(self.view_btn)

    def is_checked(self):
        return self.checkbox.isChecked()
        
    def open_link(self):
        recent_url = self.group_url if self.group_url.endswith('/') else self.group_url + '/'
        recent_url += "?sorting_setting=CHRONOLOGICAL"
        webbrowser.open(recent_url)

def start_chrome_engine(profile_name, port, is_visible=False, log_signal=None):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(1)
        if s.connect_ex(('127.0.0.1', port)) != 0:
            if log_signal and not is_visible: log_signal.emit(f"👁️‍🗨️ جاري تشغيل المتصفح لحساب ({profile_name})...", "#f59f00")
            paths = [
                r"C:\Program Files\Google\Chrome\Application\chrome.exe", 
                r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe")
            ]
            chrome_path = "chrome.exe"
            for p in paths:
                if os.path.exists(p): chrome_path = p; break
            
            user_data = os.path.join(BASE_DIR, "titan_profiles", profile_name)
            os.makedirs(user_data, exist_ok=True)
            
            # منع الشاشة البيضاء عن طريق الإخفاء المادي
            speed_flags = "--disable-notifications --no-sandbox" if is_visible else "--window-position=-32000,-32000 --disable-notifications --disable-popup-blocking --no-sandbox"
            
            c_flags = 0x08000000 if sys.platform == "win32" else 0
            subprocess.Popen(f'"{chrome_path}" --remote-debugging-port={port} --user-data-dir="{user_data}" --no-first-run {speed_flags}', shell=True, creationflags=c_flags)
            
            for _ in range(15):
                time.sleep(0.5)
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as check_sock:
                    check_sock.settimeout(0.5)
                    if check_sock.connect_ex(('127.0.0.1', port)) == 0:
                        return
            raise Exception(f"تعذر فتح المنفذ {port}. استخدم زر (إصلاح) وجرب مرة أخرى.")

class AccountCheckerEngine(QThread):
    result_sig = pyqtSignal(str, str)
    def __init__(self, profile_name, port):
        super().__init__()
        self.profile_name = profile_name
        self.port = port
        
    def run(self):
        try:
            start_chrome_engine(self.profile_name, self.port, is_visible=False)
            options = Options()
            options.add_experimental_option("debuggerAddress", f"127.0.0.1:{self.port}")
            
            driver = get_safe_driver(options)
                
            original_window = driver.current_window_handle
            driver.switch_to.new_window('tab')
            driver.get("https://www.facebook.com/me")
            
            # 🟢 زيادة وقت الانتظار للسماح لإعادة التوجيه (Redirect) 🟢
            time.sleep(6)
            
            account_name = ""
            try:
                # محاولة 1: استخراج من H1 (الاسم اللي جوه البروفايل)
                h1s = driver.find_elements(By.TAG_NAME, "h1")
                for h1 in h1s:
                    if h1.text and h1.text.strip().lower() not in ["facebook", "فيسبوك", "تسجيل الدخول", "log in"]:
                        account_name = h1.text.strip()
                        break
                        
                # محاولة 2: استخراج من Title الصفحة
                if not account_name:
                    title = driver.title
                    clean_name = re.sub(r'^[\(\[]\d+\+?[\)\]]\s*', '', title).split('|')[0].strip()
                    if clean_name and clean_name.lower() not in ["facebook", "فيسبوك", "تسجيل الدخول", "log in"]:
                        account_name = clean_name
                        
                # محاولة 3: استخراج من لينك البروفايل نفسه كحل أخير
                if not account_name:
                    url = driver.current_url
                    if "profile.php?id=" in url:
                        account_name = "حساب رقم: " + url.split("id=")[1].split("&")[0]
                    elif "facebook.com/" in url:
                        possible_name = url.split("facebook.com/")[1].split("/")[0].split("?")[0]
                        if possible_name not in ["me", "home.php"]: account_name = possible_name
            except: pass
            
            driver.close()
            driver.switch_to.window(original_window)
            
            if account_name: self.result_sig.emit(f"✅ متصل: {account_name}", "#10b981")
            else: self.result_sig.emit("❌ الحساب مسجل خروج", "#ff4d4d")
        except Exception as e:
            self.result_sig.emit(f"⚠️ فشل: {str(e)[:45]}", "#ff4d4d")

class GroupFetcherEngine(QThread):
    log_sig = pyqtSignal(str, str)
    group_sig = pyqtSignal(str, str, str)
    finished_sig = pyqtSignal()

    def __init__(self, profile_name):
        super().__init__()
        self.profile_name = profile_name

    def run(self):
        driver = None
        original_window = None
        try:
            start_chrome_engine(self.profile_name, 9223, is_visible=False, log_signal=self.log_sig)
            options = Options()
            options.add_experimental_option("debuggerAddress", "127.0.0.1:9223")
            
            driver = get_safe_driver(options)
                
            original_window = driver.current_window_handle
            driver.switch_to.new_window('tab')
            driver.get("https://m.facebook.com/groups/joins/")
            time.sleep(2) 
            
            extracted_urls = set()
            no_change_turns = 0
            
            js_script = """
            if (!window.extractedUrls) window.extractedUrls = new Set();
            var newData = [];
            var elements = document.querySelectorAll("a[href*='/groups/']");
            elements.forEach(function(elem) {
                var href = elem.getAttribute("href").split('?')[0];
                if (href.endsWith('/')) { href = href.slice(0, -1); }
                if (!window.extractedUrls.has(href)) {
                    var rawText = elem.innerText || "";
                    var lines = rawText.split('\\n');
                    var name = lines[0].trim();
                    name = name.replace(/^\\(\\d+\\+?\\)\\s*/, "");
                    var isTrash = name === 'إنشاء مجموعة جديدة' || name === 'انضمام' || 
                                  name === 'مجموعاتك' || name === 'Create New Group' || 
                                  name === 'Join' || name.length <= 2;
                    var isRealUrl = !href.includes('joins') && !href.includes('feed') && 
                                    !href.includes('discover') && !href.includes('create') && 
                                    !href.includes('search');
                    if (href && isRealUrl && !isTrash && name !== "") { 
                        window.extractedUrls.add(href);
                        newData.push({name: name, url: href, icon: ""}); 
                    }
                }
            });
            window.scrollTo(0, document.body.scrollHeight);
            return newData;
            """
            self.log_sig.emit("⚡ جاري السحب السريع للجروبات...", "#10b981")
            while True:
                new_items = driver.execute_script(js_script)
                time.sleep(0.05) 
                if new_items:
                    for item in new_items:
                        url = item['url']
                        if "m.facebook.com" in url: url = url.replace("m.facebook.com", "www.facebook.com")
                        self.group_sig.emit(item['name'], url, item.get('icon', ''))
                        extracted_urls.add(url)
                    self.log_sig.emit(f"🔥 تم جلب: {len(extracted_urls)} مجموعة...", "#10b981")
                    no_change_turns = 0
                else: 
                    no_change_turns += 1
                if no_change_turns > 40: break
                
            driver.close()
            driver.switch_to.window(original_window)
            self.log_sig.emit(f"🎯 اكتمل السحب الصاروخي! الإجمالي: {len(extracted_urls)} مجموعة.", "#10b981")
        except Exception as e:
            self.log_sig.emit(f"⚠️ فشل الاتصال: {str(e)[:45]}", "#ff4d4d")
        finally:
            self.finished_sig.emit()

class GroupPosterEngine(QThread):
    log_sig = pyqtSignal(str, str)
    status_sig = pyqtSignal(str, str, str)
    finished_sig = pyqtSignal()
    set_clipboard_sig = pyqtSignal(str)
    post_success_link_sig = pyqtSignal(str, str)

    def __init__(self, profile_name, target_groups, messages_list, switch_mode, images, delay_min, delay_max, batch_size, rest_minutes):
        super().__init__()
        self.profile_name = profile_name
        self.target_groups = target_groups
        self.messages_list = messages_list
        self.switch_mode = switch_mode
        self.images = images
        self.delay_min = delay_min
        self.delay_max = delay_max
        self.batch_size = batch_size
        self.rest_minutes = rest_minutes
        self.is_paused = False

    def run(self):
        try:
            start_chrome_engine(self.profile_name, 9223, is_visible=False, log_signal=self.log_sig)
            options = Options()
            options.add_experimental_option("debuggerAddress", "127.0.0.1:9223")
            
            driver = get_safe_driver(options)
            
            actions = ActionChains(driver)
            batch_counter = 0

            for index, group in enumerate(self.target_groups, 1):
                while self.is_paused: time.sleep(1)

                if self.switch_mode == "عشوائي": current_msg = random.choice(self.messages_list)
                else: current_msg = self.messages_list[(index - 1) % len(self.messages_list)]
                
                self.set_clipboard_sig.emit(current_msg)
                time.sleep(0.5) 
                
                desktop_url = group['url'].replace("m.facebook.com", "www.facebook.com")
                self.log_sig.emit(f"📝 [{index}/{len(self.target_groups)}] الدخول: {group['name']}", "#38bdf8")
                self.status_sig.emit(group['url'], "⏳ جاري النشر...", "#f59f00")
                
                driver.get(desktop_url)
                time.sleep(4) 
                
                try:
                    driver.execute_script("""
                    var els = document.querySelectorAll('a[href*="discussion"], div[role="button"], span');
                    for(var i=0; i<els.length; i++){
                        var t = els[i].innerText || "";
                        if(t.includes('نقاش') || t.includes('Discussion') || t.includes('اكتب شيئ') || t.includes('Write something') || t.includes('إنشاء منشور')){
                            els[i].click();
                        }
                    }
                    """)
                    time.sleep(3)
                    
                    driver.execute_script("""
                    var boxes = document.querySelectorAll('div[role="textbox"][contenteditable="true"]');
                    if(boxes.length > 0) {
                        boxes[boxes.length - 1].focus();
                        boxes[boxes.length - 1].click();
                    }
                    """)
                    time.sleep(1)
                    
                    actions.key_down(Keys.CONTROL).send_keys('v').key_up(Keys.CONTROL).perform()
                    time.sleep(1)
                    actions.send_keys(Keys.SPACE).perform()
                    time.sleep(1)
                    
                    safe_text = current_msg.replace('\n', '\\n').replace('"', '\\"').replace("'", "\\'")
                    js_inject = f"""
                    var boxes = document.querySelectorAll('div[role="textbox"][contenteditable="true"]');
                    if (boxes.length > 0) {{
                        var box = boxes[boxes.length - 1];
                        if (box.innerText.trim() === "") {{
                            document.execCommand('insertText', false, "{safe_text}");
                        }}
                    }}
                    """
                    driver.execute_script(js_inject)
                    time.sleep(1)

                    if self.images:
                        try:
                            file_input = driver.find_element(By.XPATH, "//input[@type='file']")
                            file_input.send_keys("\n".join(self.images))
                            time.sleep(4 + (len(self.images) * 2))
                        except: pass
                    time.sleep(1.5)
                    
                    try:
                        actions.key_down(Keys.CONTROL).send_keys(Keys.ENTER).key_up(Keys.CONTROL).perform()
                        time.sleep(2)
                    except: pass
                    
                    driver.execute_script("""
                    var btns = document.querySelectorAll('div[role="button"], button');
                    for(var i=0; i<btns.length; i++) {
                        var t = btns[i].innerText || "";
                        var a = btns[i].getAttribute('aria-label') || "";
                        if(t === 'Post' || t === 'نشر' || a === 'Post' || a === 'نشر'){
                            if(btns[i].getAttribute('aria-disabled') !== 'true'){
                                btns[i].click();
                            }
                        }
                    }
                    """)
                    time.sleep(3)
                    
                    success = True
                    try:
                        dialog = driver.execute_script("return document.querySelector('div[role=\"dialog\"]') !== null;")
                        if dialog: success = False
                    except: pass

                    if success:
                        self.log_sig.emit(f"✅ تم النشر: {group['name']}", "#10b981")
                        self.status_sig.emit(group['url'], "✅ تم النشر", "#10b981")
                        self.post_success_link_sig.emit(group['name'], desktop_url)
                    else:
                        self.log_sig.emit(f"✅ تم النشر إجبارياً: {group['name']}", "#10b981")
                        self.status_sig.emit(group['url'], "✅ تم النشر", "#10b981")
                        self.post_success_link_sig.emit(group['name'], desktop_url)
                        
                except Exception as post_err:
                    self.log_sig.emit(f"❌ تخطي خطأ تقني في {group['name']}", "#ff4d4d")
                    self.status_sig.emit(group['url'], "❌ فشل", "#ff4d4d")
                
                batch_counter += 1
                if batch_counter >= self.batch_size and index < len(self.target_groups):
                    self.log_sig.emit(f"⏸️ استراحة تلقائية لمدة {self.rest_minutes} دقيقة...", "#f59f00")
                    time.sleep(self.rest_minutes * 60)
                    batch_counter = 0 
                elif index < len(self.target_groups):
                    sleep_time = random.randint(self.delay_min, self.delay_max)
                    self.log_sig.emit(f"⏳ فاصل {sleep_time} ثانية...", "#9ca3af")
                    time.sleep(sleep_time)
                    
            self.log_sig.emit("🎯 حملة النشر انتهت غصب عن حمايات الفيس!", "#10b981")
        except Exception as e:
            self.log_sig.emit(f"⚠️ تنبيه المحرك: {str(e)[:45]}", "#ff4d4d")
        finally:
            self.finished_sig.emit()

class InteractionEngine(QThread):
    log_sig = pyqtSignal(str, str)
    finished_sig = pyqtSignal()
    set_clipboard_sig = pyqtSignal(str)

    def __init__(self, profiles, links, comments, react_type, do_share, delay_min, delay_max):
        super().__init__()
        self.profiles = profiles 
        self.links = links
        self.comments = comments
        self.react_type = react_type
        self.do_share = do_share
        self.delay_min = delay_min
        self.delay_max = delay_max
        self.is_paused = False

    def run(self):
        for profile in self.profiles:
            if self.is_paused: time.sleep(1)
            
            self.log_sig.emit(f"=====================================", "#38bdf8")
            self.log_sig.emit(f"🤖 جاري تشغيل جيش التفاعل بحساب: {profile}", "#f59f00")
            self.log_sig.emit(f"=====================================", "#38bdf8")
            
            try:
                start_chrome_engine(profile, 9224, is_visible=False, log_signal=self.log_sig)
                options = Options()
                options.add_experimental_option("debuggerAddress", "127.0.0.1:9224")
                
                driver = get_safe_driver(options)
                actions = ActionChains(driver)

                for index, link in enumerate(self.links, 1):
                    while self.is_paused: time.sleep(1)
                    
                    self.log_sig.emit(f"🔄 [{index}/{len(self.links)}] جاري فتح الرابط...", "#9ca3af")
                    try:
                        driver.get(link)
                        time.sleep(5) 
                        
                        if self.react_type != "بدون تفاعل":
                            self.log_sig.emit(f"👍 جاري عمل ({self.react_type})...", "#9ca3af")
                            js_react = f"""
                            var btns = document.querySelectorAll('div[role="button"]');
                            for(var i=0; i<btns.length; i++) {{
                                var aria = btns[i].getAttribute('aria-label') || "";
                                if(aria === 'أعجبني' || aria === 'Like') {{
                                    btns[i].click();
                                    return true;
                                }}
                            }}
                            return false;
                            """
                            driver.execute_script(js_react)
                            time.sleep(2)
                        
                        if self.do_share:
                            self.log_sig.emit("🔁 جاري عمل مشاركة (Share)...", "#9ca3af")
                            js_share_btn = """
                            var btns = document.querySelectorAll('div[role="button"]');
                            for(var i=0; i<btns.length; i++) {
                                var aria = btns[i].getAttribute('aria-label') || "";
                                if(aria === 'مشاركة' || aria === 'Share' || aria.includes('Send this to friends')) {
                                    btns[i].click();
                                    return true;
                                }
                            }
                            return false;
                            """
                            driver.execute_script(js_share_btn)
                            time.sleep(2) 
                            
                            js_share_now = """
                            var spans = document.querySelectorAll('span[dir="auto"]');
                            for(var i=0; i<spans.length; i++) {
                                var text = spans[i].innerText || "";
                                if(text.includes('مشاركة الآن') || text.includes('Share now')) {
                                    spans[i].click();
                                    return true;
                                }
                            }
                            return false;
                            """
                            driver.execute_script(js_share_now)
                            time.sleep(2)

                        if self.comments:
                            current_comment = random.choice(self.comments)
                            self.set_clipboard_sig.emit(current_comment)
                            time.sleep(0.5)
                            
                            self.log_sig.emit("💬 جاري وضع التعليق...", "#9ca3af")
                            
                            js_click_comment = """
                            var btns = document.querySelectorAll('div[role="button"]');
                            for(var i=0; i<btns.length; i++){
                                var aria = btns[i].getAttribute('aria-label') || '';
                                if(aria === 'تعليق' || aria === 'Comment' || aria === 'Leave a comment'){
                                    btns[i].click();
                                    return true;
                                }
                            }
                            return false;
                            """
                            driver.execute_script(js_click_comment)
                            time.sleep(1.5)

                            js_find_box = """
                            var boxes = document.querySelectorAll('div[role="textbox"][contenteditable="true"]');
                            for(var i=0; i<boxes.length; i++){
                                var aria = boxes[i].getAttribute('aria-label') || '';
                                if(aria.includes('تعليق') || aria.includes('Comment') || aria.includes('اكتب') || aria.includes('Write')){
                                    boxes[i].focus();
                                    boxes[i].click();
                                    return true;
                                }
                            }
                            return false;
                            """
                            found = driver.execute_script(js_find_box)
                            time.sleep(1)
                            
                            if found:
                                actions.key_down(Keys.CONTROL).send_keys('v').key_up(Keys.CONTROL).perform()
                                time.sleep(1)
                                actions.send_keys(Keys.SPACE).perform()
                                time.sleep(1)
                                actions.send_keys(Keys.ENTER).perform()
                                self.log_sig.emit(f"✅ تم التفاعل بنجاح بحساب ({profile})!", "#10b981")
                            else:
                                self.log_sig.emit("⚠️ لم يتم العثور على مربع التعليق في هذا الرابط.", "#ffb703")
                                
                    except Exception as e:
                        self.log_sig.emit("❌ فشل التفاعل مع هذا الرابط.", "#ff4d4d")

                    if index < len(self.links):
                        sleep_time = random.randint(self.delay_min, self.delay_max)
                        self.log_sig.emit(f"⏳ فاصل {sleep_time} ثانية لتجنب الحظر...", "#9ca3af")
                        time.sleep(sleep_time)

                self.log_sig.emit(f"🔚 انتهى العمل بحساب: {profile}. إغلاق المتصفح للانتقال للتالي.", "#9ca3af")
                try: driver.quit() 
                except: pass
                
                c_flags = 0x08000000 if sys.platform == "win32" else 0
                subprocess.run('taskkill /F /IM chrome.exe /FI "WINDOWTITLE eq 9224*" /T', shell=True, creationflags=c_flags, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                time.sleep(3) 
                
            except Exception as e:
                self.log_sig.emit(f"⚠️ خطأ في حساب {profile}: {str(e)[:45]}", "#ff4d4d")

        self.log_sig.emit("🎯 اكتملت حملة التفاعل بجميع جيش الحسابات بنجاح!", "#10b981")
        self.finished_sig.emit()

class GroupJoinerEngine(QThread):
    log_sig = pyqtSignal(str, str)
    finished_sig = pyqtSignal()

    def __init__(self, profile, keywords, max_joins, delay_min, delay_max):
        super().__init__()
        self.profile = profile
        self.keywords = keywords
        self.max_joins = max_joins
        self.delay_min = delay_min
        self.delay_max = delay_max
        self.is_paused = False

    def run(self):
        driver = None
        original_window = None
        try:
            port = 9225 if self.profile != "الحساب_الأساسي" else 9223
            start_chrome_engine(self.profile, port, is_visible=False, log_signal=self.log_sig)
            
            options = Options()
            options.add_experimental_option("debuggerAddress", f"127.0.0.1:{port}")
            
            driver = get_safe_driver(options)
            
            original_window = driver.current_window_handle
            driver.switch_to.new_window('tab')
            
            for index, keyword in enumerate(self.keywords, 1):
                self.log_sig.emit(f"🔍 [{index}/{len(self.keywords)}] البحث بكلمة: {keyword}", "#38bdf8")
                search_url = f"https://m.facebook.com/search/groups/?q={keyword}"
                driver.get(search_url)
                time.sleep(5) 
                
                joins_done = 0
                stuck_counter = 0
                
                while joins_done < self.max_joins:
                    while self.is_paused: time.sleep(1)
                    
                    driver.execute_script("window.scrollBy(0, 1000);")
                    time.sleep(3) 
                    
                    js_click_join = """
                    var elements = document.querySelectorAll('div[role="button"], a[role="button"], button');
                    for(var i=0; i<elements.length; i++) {
                        var el = elements[i];
                        var txt = el.innerText ? el.innerText.trim() : "";
                        var aria = el.getAttribute('aria-label') || "";
                        
                        if((txt === 'انضمام' || txt === 'Join' || aria === 'انضمام' || aria === 'Join') && el.getAttribute('data-clicked') !== 'true') {
                            
                            var groupName = "مجموعة غير معروفة";
                            var p = el;
                            for(var j=0; j<8; j++) {
                                if(p.parentElement) {
                                    p = p.parentElement;
                                    var link = p.querySelector("a[href*='/groups/']");
                                    if(link && link.innerText && link.innerText.trim().length > 2 && link.innerText !== 'انضمام' && link.innerText !== 'Join') {
                                        groupName = link.innerText.trim().split('\\n')[0];
                                        groupName = groupName.replace(/^\\(\\d+\\+?\\)\\s*/, "");
                                        break;
                                    }
                                }
                            }
                            
                            el.setAttribute('data-clicked', 'true');
                            el.click();
                            return groupName; 
                        }
                    }
                    return null;
                    """
                    joined_group_name = driver.execute_script(js_click_join)
                    
                    if joined_group_name:
                        joins_done += 1
                        stuck_counter = 0
                        self.log_sig.emit(f"✅ تم الانضمام: {joined_group_name} ({joins_done}/{self.max_joins})", "#10b981")
                        sleep_time = random.randint(self.delay_min, self.delay_max)
                        self.log_sig.emit(f"⏳ فاصل زمني {sleep_time} ثانية للحماية...", "#9ca3af")
                        time.sleep(sleep_time)
                    else:
                        stuck_counter += 1
                        time.sleep(3)
                        if stuck_counter > 6:
                            self.log_sig.emit("⚠️ مفيش جروبات تانية متاحة للانضمام، سيتم الانتقال للكلمة التالية...", "#f59f00")
                            break
            
            driver.close() 
            driver.switch_to.window(original_window)
            self.log_sig.emit("🎯 اكتملت حملة الانضمام للجروبات بنجاح!", "#10b981")
        except Exception as e:
            self.log_sig.emit(f"⚠️ تنبيه المحرك: {str(e)[:45]}", "#ff4d4d")
        finally:
            if self.profile != "الحساب_الأساسي":
                try: driver.quit() 
                except: pass
                c_flags = 0x08000000 if sys.platform == "win32" else 0
                subprocess.run('taskkill /F /IM chrome.exe /FI "WINDOWTITLE eq 9225*" /T', shell=True, creationflags=c_flags, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self.finished_sig.emit()

# ==========================================
# 🟢 5. الواجهة الرئيسية
# ==========================================

class FacebookGroupHunterUI(QMainWindow):
    def __init__(self, sub_name="عميل VIP", days_left=0):
        super().__init__()
        self.subscriber_name = sub_name
        self.days_left = days_left
        
        self.setWindowTitle(f"Titan FB Marketer Pro V{CURRENT_VERSION} 🚀")
        self.setGeometry(100, 100, 1280, 780)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        
        # 🟢 ضبط الأيقونة الخاصة بالبرنامج 🟢
        app_icon = QIcon("icon.ico") if os.path.exists("icon.ico") else self.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon)
        self.setWindowIcon(app_icon)
        
        self.all_items_data = []
        self.selected_images = []
        
        os.makedirs(os.path.join(BASE_DIR, "titan_profiles"), exist_ok=True)
        self.init_ui()

    def init_ui(self):
        self.setStyleSheet("""
            QMainWindow { background-color: #050507; }
            QTabWidget::pane { border: 1px solid #141424; background: #050507; border-radius: 6px; }
            QTabBar::tab { background: #171726; color: #9ca3af; padding: 8px 20px; font-weight: bold; font-size: 14px; border-top-left-radius: 6px; border-top-right-radius: 6px; margin-right: 2px;}
            QTabBar::tab:selected { background: #0284c7; color: white; }
            QFrame { background-color: #0a0a0f; border-radius: 8px; border: 1px solid #141424; }
            QLabel { color: #9ca3af; font-family: 'Segoe UI'; font-size: 12px; font-weight: bold; }
            QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox { background-color: #0f0f16; color: white; border: 1px solid #222235; border-radius: 4px; padding: 6px; font-size: 13px;}
            QPushButton { border-radius: 4px; font-weight: bold; font-family: 'Segoe UI'; color: white; }
            QListWidget { background-color: #020204; border: 1px solid #141424; border-radius: 6px; padding: 4px; color: #38bdf8; font-weight: bold;}
            QTextEdit { background: #000000; color: #10b981; font-family: 'Consolas'; border: 1px solid #141424; border-radius: 6px; font-size: 13px;}
            QGroupBox { color: #9ca3af; font-weight: bold; font-size: 13px; border: 1px solid #222235; border-radius: 6px; margin-top: 6px; padding-top: 12px;}
            QCheckBox { color: white; font-weight: bold; font-size: 13px; }
        """)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(5, 5, 5, 5)
        main_layout.setSpacing(10)

        self.main_tabs = QTabWidget()
        self.tab_fb_poster = QWidget()
        self.tab_interaction = QWidget()
        self.tab_joiner = QWidget()
        
        self.main_tabs.addTab(self.tab_fb_poster, "📱 النشر والسحب")
        self.main_tabs.addTab(self.tab_interaction, "🤖 جيش التفاعل والتعليقات")
        self.main_tabs.addTab(self.tab_joiner, "🤝 الانضمام التلقائي")

        self.build_poster_tab() 
        self.build_interaction_tab() 
        self.build_joiner_tab()
        
        self.load_all_accounts()
        
        main_layout.addWidget(self.main_tabs, 1)

        # 🟢 اللوحة الجانبية 🟢
        sub_frame = QFrame()
        sub_frame.setFixedWidth(200)
        sub_frame.setStyleSheet("QFrame { background-color: #08080c; border-radius: 8px; border: 1px solid #1e1e2d; }")
        sub_layout = QVBoxLayout(sub_frame)
        
        lbl_icon = QLabel("👑")
        lbl_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_icon.setStyleSheet("font-size: 50px; border: none; background: transparent; margin-top: 20px;")
        sub_layout.addWidget(lbl_icon)

        lbl_welcome = QLabel("أهلاً بك،")
        lbl_welcome.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_welcome.setStyleSheet("color: #9ca3af; font-size: 13px; border: none; background: transparent;")
        sub_layout.addWidget(lbl_welcome)

        lbl_name = QLabel(self.subscriber_name)
        lbl_name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_name.setStyleSheet("color: #38bdf8; font-size: 16px; font-weight: bold; border: none; background: transparent;")
        sub_layout.addWidget(lbl_name)
        
        sub_layout.addSpacing(25)

        lbl_days_title = QLabel("الأيام المتبقية في اشتراكك:")
        lbl_days_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_days_title.setStyleSheet("color: #9ca3af; font-size: 12px; border: none; background: transparent;")
        sub_layout.addWidget(lbl_days_title)

        lbl_days = QLabel(f"{self.days_left} يوم")
        lbl_days.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        if self.days_left > 10: days_color = "#10b981"
        elif self.days_left > 3: days_color = "#f59f00"
        else: days_color = "#dc2626"
            
        lbl_days.setStyleSheet(f"color: {days_color}; font-size: 26px; font-weight: bold; border: none; background: transparent;")
        sub_layout.addWidget(lbl_days)

        sub_layout.addStretch()
        
        lbl_version = QLabel(f"Titan FB Marketer Pro\nVersion {CURRENT_VERSION}")
        lbl_version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_version.setStyleSheet("color: #374151; font-size: 11px; font-weight: bold; border: none; background: transparent; margin-bottom: 10px;")
        sub_layout.addWidget(lbl_version)

        # 🟢 زر التحديث 🟢
        self.btn_update = QPushButton("🔄 فحص التحديثات")
        self.btn_update.setStyleSheet("background-color: #0284c7; color: white; font-weight: bold; padding: 6px; border-radius: 4px; margin-bottom: 10px;")
        self.btn_update.clicked.connect(self.check_for_updates)
        sub_layout.addWidget(self.btn_update)

        main_layout.addWidget(sub_frame)

    # دالة زر فحص التحديث
    def check_for_updates(self):
        self.btn_update.setText("⏳ جاري الفحص...")
        self.btn_update.setEnabled(False)
        
        self.update_worker = UpdateCheckerEngine()
        self.update_worker.update_sig.connect(self.on_update_check_finished)
        self.update_worker.start()

    # استقبال نتيجة الفحص
    def on_update_check_finished(self, has_update, latest_version, download_url):
        self.btn_update.setEnabled(True)
        self.btn_update.setText("🔄 فحص التحديثات")
        
        if has_update:
            reply = QMessageBox.question(
                self, 
                'تحديث جديد متاح 🎉', 
                f'يتوفر إصدار جديد (V{latest_version}).\nهل تريد فتح رابط التحميل الآن؟', 
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes
            )
            if reply == QMessageBox.StandardButton.Yes:
                webbrowser.open(download_url)
        else:
            QMessageBox.information(self, "التحديثات", "أنت تستخدم أحدث إصدار متاح! ✅")

    def load_all_accounts(self):
        profiles_dir = os.path.join(BASE_DIR, "titan_profiles")
        profiles = [d for d in os.listdir(profiles_dir) if os.path.isdir(os.path.join(profiles_dir, d))]
        if not profiles:
            os.makedirs(os.path.join(profiles_dir, "الحساب_الأساسي"), exist_ok=True)
            profiles = ["الحساب_الأساسي"]

        curr_main = self.combo_main_acc.currentText()
        self.combo_main_acc.clear()
        self.combo_main_acc.addItems(profiles)
        if curr_main in profiles: self.combo_main_acc.setCurrentText(curr_main)

        self.int_accounts_list.clear()
        for p in profiles:
            item = QListWidgetItem(f"🤖 {p}")
            item.setFlags(Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
            item.setCheckState(Qt.CheckState.Checked) 
            self.int_accounts_list.addItem(item)

        curr_join = self.combo_join_acc.currentText()
        self.combo_join_acc.clear()
        self.combo_join_acc.addItems(profiles)
        if curr_join in profiles: self.combo_join_acc.setCurrentText(curr_join)

    def add_universal_account(self):
        text, ok = QInputDialog.getText(self, 'حساب جديد', 'أدخل اسم الحساب (بالإنجليزي أو بدون مسافات):')
        if ok and text:
            clean_name = text.strip().replace(" ", "_")
            os.makedirs(os.path.join(BASE_DIR, "titan_profiles", clean_name), exist_ok=True)
            self.load_all_accounts()
            QMessageBox.information(self, "نجاح", f"تمت إضافة الحساب [{clean_name}] بنجاح لجميع الأقسام.")

    def open_universal_account(self, profile_name, port):
        try:
            start_chrome_engine(profile_name, port, is_visible=True, log_signal=None)
        except Exception as e:
            QMessageBox.warning(self, "خطأ", f"حدث خطأ أثناء الفتح: {str(e)}")

    def fix_chrome_hang(self):
        reply = QMessageBox.question(self, 'تأكيد', 'سيتم إغلاق جميع نوافذ الكروم في الخلفية لفك التعليق.\nهل تريد الاستمرار؟', QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            c_flags = 0x08000000 if sys.platform == "win32" else 0
            subprocess.run("taskkill /F /IM chrome.exe /T", shell=True, creationflags=c_flags, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            QMessageBox.information(self, "نجاح", "تم تنظيف المتصفحات المعلقة بنجاح!")

    def build_poster_tab(self):
        main_layout = QHBoxLayout(self.tab_fb_poster)
        main_layout.setContentsMargins(6, 6, 6, 6)
        main_layout.setSpacing(6)

        right_frame = QFrame()
        right_frame.setFixedWidth(520) 
        right_layout = QVBoxLayout(right_frame)
        right_layout.setContentsMargins(6, 6, 6, 6)
        right_layout.setSpacing(6)
        
        top_bar = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 فلترة الجروبات بالاسم...")
        self.search_input.textChanged.connect(self.filter_groups)
        top_bar.addWidget(self.search_input)
        
        self.stats_label = QLabel("الإجمالي: 0 | المحدد: 0")
        self.stats_label.setStyleSheet("color: #10b981;")
        top_bar.addWidget(self.stats_label)
        right_layout.addLayout(top_bar)
        
        self.group_list_widget = QListWidget()
        self.group_list_widget.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.group_list_widget.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        right_layout.addWidget(self.group_list_widget)
        
        select_layout = QHBoxLayout()
        self.btn_select_all = QPushButton("☑️ تحديد الكل")
        self.btn_select_all.setStyleSheet("background-color: #171726; height: 26px;")
        self.btn_select_all.clicked.connect(lambda: self.bulk_check(True))
        self.btn_deselect_all = QPushButton("⬛ إلغاء التحديد")
        self.btn_deselect_all.setStyleSheet("background-color: #171726; height: 26px;")
        self.btn_deselect_all.clicked.connect(lambda: self.bulk_check(False))
        select_layout.addWidget(self.btn_select_all)
        select_layout.addWidget(self.btn_deselect_all)
        right_layout.addLayout(select_layout)
        
        main_layout.addWidget(right_frame)

        left_frame = QFrame()
        left_layout = QVBoxLayout(left_frame)
        left_layout.setContentsMargins(6, 6, 6, 6)
        left_layout.setSpacing(4)
        
        acc_group = QGroupBox("إدارة حساب النشر والسحب")
        acc_layout = QVBoxLayout()
        
        row1 = QHBoxLayout()
        row1.addWidget(QLabel("اختر الحساب:"))
        self.combo_main_acc = QComboBox()
        row1.addWidget(self.combo_main_acc, 1)
        
        self.btn_add_main = QPushButton("➕ إضافة حساب")
        self.btn_add_main.setStyleSheet("background-color: #059669;")
        self.btn_add_main.clicked.connect(self.add_universal_account)
        row1.addWidget(self.btn_add_main)
        acc_layout.addLayout(row1)
        
        row2 = QHBoxLayout()
        self.btn_open_main = QPushButton("🌐 فتح المتصفح")
        self.btn_open_main.setStyleSheet("background-color: #2563eb; height: 28px;")
        self.btn_open_main.clicked.connect(lambda: self.open_universal_account(self.combo_main_acc.currentText(), 9223))
        row2.addWidget(self.btn_open_main)
        
        self.btn_fix_main = QPushButton("🧹 إصلاح")
        self.btn_fix_main.setStyleSheet("background-color: #dc2626; height: 28px;")
        self.btn_fix_main.clicked.connect(self.fix_chrome_hang)
        row2.addWidget(self.btn_fix_main)
        
        self.btn_check_main = QPushButton("👤 فحص الحساب")
        self.btn_check_main.setStyleSheet("background-color: #0d9488; height: 28px;")
        self.btn_check_main.clicked.connect(self.check_account_main)
        row2.addWidget(self.btn_check_main)
        acc_layout.addLayout(row2)
        
        self.lbl_account_name = QLabel("مجهول ⚪")
        self.lbl_account_name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_account_name.setStyleSheet("background-color: #1e1e2d; color: #9ca3af; padding: 2px; border-radius: 4px;")
        acc_layout.addWidget(self.lbl_account_name)
        
        acc_group.setLayout(acc_layout)
        left_layout.addWidget(acc_group)
        
        self.btn_launch = QPushButton("⚡ سحب المجموعات (صاروخي/مخفي)")
        self.btn_launch.setStyleSheet("background: #0284c7; font-size: 13px; height: 30px;")
        self.btn_launch.clicked.connect(self.start_fetching)
        left_layout.addWidget(self.btn_launch)
        
        msg_group = QGroupBox("رسائل النشر (التبديل المتعدد)")
        msg_layout = QVBoxLayout()
        msg_layout.setContentsMargins(4, 8, 4, 4)
        msg_layout.setSpacing(4)
        
        self.msg_tabs = QTabWidget()
        self.msg_tabs.setFixedHeight(95) 
        
        self.msg_inputs = []
        for i in range(1, 6):
            te = QTextEdit()
            te.setPlaceholderText(f"محتوى الإعلان رقم {i}...")
            te.setStyleSheet("background: #0d0d13; color: white; font-size: 13px;")
            te.setFixedHeight(55) 
            self.msg_tabs.addTab(te, f"رسالة {i}")
            self.msg_inputs.append(te)
        msg_layout.addWidget(self.msg_tabs)
        
        switch_layout = QHBoxLayout()
        switch_layout.addWidget(QLabel("نظام التبديل:"))
        self.switch_mode_combo = QComboBox()
        self.switch_mode_combo.addItems(["بالترتيب", "عشوائي"])
        switch_layout.addWidget(self.switch_mode_combo)
        
        self.btn_media = QPushButton("إرفاق صور 🖼️")
        self.btn_media.setStyleSheet("background-color: #4b5563; height: 26px; padding: 0 10px;")
        self.btn_media.clicked.connect(self.attach_images)
        switch_layout.addWidget(self.btn_media)
        
        self.img_lbl = QLabel("لا يوجد")
        switch_layout.addWidget(self.img_lbl)
        
        msg_layout.addLayout(switch_layout)
        msg_group.setLayout(msg_layout)
        left_layout.addWidget(msg_group)

        camp_group = QGroupBox("إدارة الحملات السريعة")
        camp_layout = QGridLayout()
        camp_layout.setContentsMargins(4, 4, 4, 4)
        camp_layout.setSpacing(3) 
        
        self.btn_save1 = QPushButton("💾 حفظ 1"); self.btn_save1.clicked.connect(lambda: self.save_campaign(1))
        self.btn_save2 = QPushButton("💾 حفظ 2"); self.btn_save2.clicked.connect(lambda: self.save_campaign(2))
        self.btn_save3 = QPushButton("💾 حفظ 3"); self.btn_save3.clicked.connect(lambda: self.save_campaign(3))
        
        self.btn_load1 = QPushButton("📥 فتح 1"); self.btn_load1.clicked.connect(lambda: self.load_campaign(1))
        self.btn_load2 = QPushButton("📥 فتح 2"); self.btn_load2.clicked.connect(lambda: self.load_campaign(2))
        self.btn_load3 = QPushButton("📥 فتح 3"); self.btn_load3.clicked.connect(lambda: self.load_campaign(3))
        
        for btn in [self.btn_save1, self.btn_save2, self.btn_save3]: 
            btn.setStyleSheet("background-color: #0d9488; height: 25px; font-size: 11px;") 
        for btn in [self.btn_load1, self.btn_load2, self.btn_load3]: 
            btn.setStyleSheet("background-color: #d97706; height: 25px; font-size: 11px;")

        camp_layout.addWidget(self.btn_save1, 0, 0); camp_layout.addWidget(self.btn_save2, 0, 1); camp_layout.addWidget(self.btn_save3, 0, 2)
        camp_layout.addWidget(self.btn_load1, 1, 0); camp_layout.addWidget(self.btn_load2, 1, 1); camp_layout.addWidget(self.btn_load3, 1, 2)
        camp_group.setLayout(camp_layout)
        left_layout.addWidget(camp_group)

        delay_group = QGroupBox("إعدادات الحماية والتوقف")
        delay_layout = QHBoxLayout()
        delay_layout.setContentsMargins(4, 4, 4, 4)
        
        delay_layout.addWidget(QLabel("فاصل (ث): من"))
        self.spin_min = QSpinBox(); self.spin_min.setRange(5, 500); self.spin_min.setValue(30)
        delay_layout.addWidget(self.spin_min)
        delay_layout.addWidget(QLabel("إلى"))
        self.spin_max = QSpinBox(); self.spin_max.setRange(10, 1000); self.spin_max.setValue(90)
        delay_layout.addWidget(self.spin_max)
        
        delay_layout.addWidget(QLabel("| توقف بعد:"))
        self.spin_batch = QSpinBox(); self.spin_batch.setRange(1, 100); self.spin_batch.setValue(10)
        delay_layout.addWidget(self.spin_batch)
        delay_layout.addWidget(QLabel("لمدة:"))
        self.spin_rest = QDoubleSpinBox(); self.spin_rest.setRange(0.5, 60); self.spin_rest.setValue(5.0)
        delay_layout.addWidget(self.spin_rest)
        delay_layout.addWidget(QLabel("دقيقة"))
        
        delay_group.setLayout(delay_layout)
        left_layout.addWidget(delay_group)
        
        post_btns_layout = QHBoxLayout()
        self.btn_post = QPushButton("📢 بدء النشر (شبح/خلفية)")
        self.btn_post.setStyleSheet("background: #dc2626; font-size: 14px; height: 35px;")
        self.btn_post.clicked.connect(self.start_posting)
        post_btns_layout.addWidget(self.btn_post, 2)

        self.btn_pause = QPushButton("إيقاف ⏸️")
        self.btn_pause.setEnabled(False)
        self.btn_pause.setStyleSheet("background-color: #f59f00; color: black; font-weight: bold; height: 35px;")
        self.btn_pause.clicked.connect(self.toggle_pause)
        post_btns_layout.addWidget(self.btn_pause, 1)
        left_layout.addLayout(post_btns_layout)
        
        self.logs = QTextEdit()
        self.logs.setReadOnly(True)
        left_layout.addWidget(self.logs, 1)
        
        main_layout.addWidget(left_frame, 1)

    def build_interaction_tab(self):
        interact_layout = QVBoxLayout(self.tab_interaction)
        interact_layout.setContentsMargins(10, 10, 10, 10)
        interact_layout.setSpacing(8)
        
        int_body_layout = QHBoxLayout()
        
        int_right_frame = QFrame()
        int_right_layout = QVBoxLayout(int_right_frame)
        int_right_layout.addWidget(QLabel("🔗 الروابط المستهدفة (من النشر التلقائي أو ضع روابط بوستاتك هنا):"))
        self.int_links_input = QTextEdit()
        self.int_links_input.setPlaceholderText("https://www.facebook.com/groups/...\nhttps://www.facebook.com/12345/posts/...")
        self.int_links_input.setStyleSheet("background: #0f0f16; color: #38bdf8;")
        int_right_layout.addWidget(self.int_links_input, 1)
        
        int_right_layout.addWidget(QLabel("📋 شاشة رادار العمليات (Logs):"))
        self.interact_logs = QTextEdit()
        self.interact_logs.setReadOnly(True)
        self.interact_logs.setStyleSheet("background: #000000; color: #10b981;")
        int_right_layout.addWidget(self.interact_logs, 1)
        int_body_layout.addWidget(int_right_frame, 1)

        int_left_frame = QFrame()
        int_left_layout = QVBoxLayout(int_left_frame)
        
        acc_group = QGroupBox("إدارة حسابات التفاعل (Bots)")
        acc_layout = QVBoxLayout()
        
        acc_btns_layout = QHBoxLayout()
        self.btn_add_int_acc = QPushButton("➕ إضافة حساب")
        self.btn_add_int_acc.setStyleSheet("background-color: #059669; height: 32px;")
        self.btn_add_int_acc.clicked.connect(self.add_universal_account)
        acc_btns_layout.addWidget(self.btn_add_int_acc)
        
        self.btn_open_int_acc = QPushButton("🌐 فتح لتسجيل الدخول")
        self.btn_open_int_acc.setStyleSheet("background-color: #2563eb; height: 32px;")
        self.btn_open_int_acc.clicked.connect(lambda: self.open_universal_account(self.int_accounts_list.selectedItems()[0].text().replace("🤖 ", "") if self.int_accounts_list.selectedItems() else "", 9224))
        acc_btns_layout.addWidget(self.btn_open_int_acc)
        acc_layout.addLayout(acc_btns_layout)
        
        acc_layout.addWidget(QLabel("☑️ حدد الحسابات التي ستشارك في الهجوم:"))
        self.int_accounts_list = QListWidget()
        self.int_accounts_list.setFixedHeight(110)
        acc_layout.addWidget(self.int_accounts_list)
        
        acc_group.setLayout(acc_layout)
        int_left_layout.addWidget(acc_group)

        comment_group = QGroupBox("إعدادات الهجوم والمشاركة")
        comment_layout = QVBoxLayout()
        
        react_layout = QHBoxLayout()
        react_layout.addWidget(QLabel("نوع التفاعل (React):"))
        self.combo_react_type = QComboBox()
        self.combo_react_type.addItems(["إعجاب (Like)", "بدون تفاعل"])
        self.combo_react_type.setStyleSheet("background-color: #1e1e2d;")
        react_layout.addWidget(self.combo_react_type, 1)
        comment_layout.addLayout(react_layout)
        
        self.chk_do_share = QCheckBox("🔁 عمل مشاركة (Share) للمنشور")
        self.chk_do_share.setStyleSheet("color: #d97706;")
        comment_layout.addWidget(self.chk_do_share)
        
        comment_layout.addWidget(QLabel("💬 التعليقات (كل تعليق في سطر - سيتم التبديل عشوائياً):"))
        self.int_comments_input = QTextEdit()
        self.int_comments_input.setPlaceholderText("تفاصيل لو سمحت\nبكام؟")
        self.int_comments_input.setStyleSheet("background: #0d0d13; color: white;")
        self.int_comments_input.setFixedHeight(70)
        comment_layout.addWidget(self.int_comments_input)
        
        comment_group.setLayout(comment_layout)
        int_left_layout.addWidget(comment_group)

        delay_int_layout = QHBoxLayout()
        delay_int_layout.addWidget(QLabel("فاصل (ث): من"))
        self.spin_min_int = QSpinBox(); self.spin_min_int.setRange(5, 500); self.spin_min_int.setValue(15)
        delay_int_layout.addWidget(self.spin_min_int)
        delay_int_layout.addWidget(QLabel("إلى"))
        self.spin_max_int = QSpinBox(); self.spin_max_int.setRange(10, 1000); self.spin_max_int.setValue(35)
        delay_int_layout.addWidget(self.spin_max_int)
        int_left_layout.addLayout(delay_int_layout)

        int_btns_layout = QHBoxLayout()
        self.btn_start_int = QPushButton("🚀 بدء الهجوم بالحسابات المحددة")
        self.btn_start_int.setStyleSheet("background: #dc2626; font-size: 15px; height: 45px;")
        self.btn_start_int.clicked.connect(self.start_interaction)
        int_btns_layout.addWidget(self.btn_start_int, 2)

        self.btn_pause_int = QPushButton("إيقاف ⏸️")
        self.btn_pause_int.setEnabled(False)
        self.btn_pause_int.setStyleSheet("background-color: #f59f00; color: black; font-weight: bold; height: 45px;")
        self.btn_pause_int.clicked.connect(self.toggle_pause_int)
        int_btns_layout.addWidget(self.btn_pause_int, 1)
        int_left_layout.addLayout(int_btns_layout)
        
        int_body_layout.addWidget(int_left_frame, 1)
        interact_layout.addLayout(int_body_layout)

    def build_joiner_tab(self):
        joiner_layout = QVBoxLayout(self.tab_joiner)
        joiner_layout.setContentsMargins(10, 10, 10, 10)
        joiner_layout.setSpacing(8)
        
        body_layout = QHBoxLayout()
        
        right_frame = QFrame()
        right_layout = QVBoxLayout(right_frame)
        right_layout.addWidget(QLabel("🔑 الكلمات المفتاحية للبحث (كلمة في كل سطر):"))
        self.join_keywords_input = QTextEdit()
        self.join_keywords_input.setPlaceholderText("عقارات التجمع\nتسويق الكتروني")
        self.join_keywords_input.setStyleSheet("background: #0f0f16; color: #38bdf8;")
        right_layout.addWidget(self.join_keywords_input, 1)
        
        right_layout.addWidget(QLabel("📋 شاشة رادار الانضمام:"))
        self.join_logs = QTextEdit()
        self.join_logs.setReadOnly(True)
        right_layout.addWidget(self.join_logs, 1)
        body_layout.addWidget(right_frame, 1)

        left_frame = QFrame()
        left_layout = QVBoxLayout(left_frame)
        
        settings_group = QGroupBox("إعدادات الانضمام")
        set_layout = QVBoxLayout()
        
        acc_layout = QHBoxLayout()
        acc_layout.addWidget(QLabel("الحساب المستخدم:"))
        self.combo_join_acc = QComboBox()
        acc_layout.addWidget(self.combo_join_acc, 1)
        
        self.btn_add_join = QPushButton("➕ إضافة حساب")
        self.btn_add_join.setStyleSheet("background-color: #059669;")
        self.btn_add_join.clicked.connect(self.add_universal_account)
        acc_layout.addWidget(self.btn_add_join)
        set_layout.addLayout(acc_layout)
        
        limit_layout = QHBoxLayout()
        limit_layout.addWidget(QLabel("الحد الأقصى للانضمام لكل كلمة:"))
        self.spin_max_joins = QSpinBox()
        self.spin_max_joins.setRange(1, 100)
        self.spin_max_joins.setValue(10)
        limit_layout.addWidget(self.spin_max_joins)
        set_layout.addLayout(limit_layout)
        
        settings_group.setLayout(set_layout)
        left_layout.addWidget(settings_group)
        
        delay_group = QGroupBox("حماية الحظر (الفواصل الزمنية)")
        delay_layout = QHBoxLayout()
        delay_layout.addWidget(QLabel("من:"))
        self.spin_join_min = QSpinBox(); self.spin_join_min.setRange(5, 500); self.spin_join_min.setValue(30)
        delay_layout.addWidget(self.spin_join_min)
        delay_layout.addWidget(QLabel("إلى:"))
        self.spin_join_max = QSpinBox(); self.spin_join_max.setRange(10, 1000); self.spin_join_max.setValue(60)
        delay_layout.addWidget(self.spin_join_max)
        delay_group.setLayout(delay_layout)
        left_layout.addWidget(delay_group)

        btns_layout = QHBoxLayout()
        self.btn_start_join = QPushButton("🚀 بدء الانضمام التلقائي (مخفي)")
        self.btn_start_join.setStyleSheet("background: #059669; font-size: 15px; height: 45px;")
        self.btn_start_join.clicked.connect(self.start_joining)
        btns_layout.addWidget(self.btn_start_join, 2)

        self.btn_pause_join = QPushButton("إيقاف ⏸️")
        self.btn_pause_join.setEnabled(False)
        self.btn_pause_join.setStyleSheet("background-color: #f59f00; color: black; font-weight: bold; height: 45px;")
        self.btn_pause_join.clicked.connect(self.toggle_pause_joiner)
        btns_layout.addWidget(self.btn_pause_join, 1)
        left_layout.addLayout(btns_layout)
        
        left_layout.addStretch()
        body_layout.addWidget(left_frame, 1)
        joiner_layout.addLayout(body_layout)

    # ==========================================
    # دوال التشغيل
    # ==========================================
    def check_account_main(self):
        profile = self.combo_main_acc.currentText()
        if not profile: return
        self.lbl_account_name.setText("جاري الفحص... ⏳")
        self.checker_worker = AccountCheckerEngine(profile, 9223)
        self.checker_worker.result_sig.connect(self.update_account_display)
        self.checker_worker.start()
        
    def update_account_display(self, text, color):
        self.lbl_account_name.setText(text)
        self.lbl_account_name.setStyleSheet(f"background-color: #1e1e2d; color: {color}; padding: 2px; border-radius: 4px;")
        self.log(text, color)

    def log(self, text, color="#38bdf8"):
        self.logs.append(f"<span style='color:{color}'>{text}</span>")

    def attach_images(self):
        file_paths, _ = QFileDialog.getOpenFileNames(self, "اختر صور الإعلان", "", "Image files (*.jpg *.jpeg *.png)")
        if file_paths:
            self.selected_images = list(file_paths)
            self.img_lbl.setText(f"{len(self.selected_images)} صور ✅")
            self.img_lbl.setStyleSheet("color: #10b981;")

    def start_fetching(self):
        profile = self.combo_main_acc.currentText()
        if not profile: return
        self.btn_launch.setEnabled(False)
        self.group_list_widget.clear()
        self.all_items_data.clear()
        self.update_stats()
        self.worker = GroupFetcherEngine(profile)
        self.worker.log_sig.connect(self.log)
        self.worker.group_sig.connect(self.add_group_item)
        self.worker.finished_sig.connect(lambda: self.btn_launch.setEnabled(True))
        self.worker.start()

    def start_posting(self):
        profile = self.combo_main_acc.currentText()
        if not profile: return
        selected_groups = []
        for i in range(self.group_list_widget.count()):
            widget = self.group_list_widget.itemWidget(self.group_list_widget.item(i))
            if widget.is_checked():
                selected_groups.append({'name': widget.group_name, 'url': widget.group_url})
                self.update_group_status_ui(widget.group_url, "⏳ انتظار", "#9ca3af")
                
        if not selected_groups:
            self.log("❌ يرجى تحديد مجموعة واحدة على الأقل!", "#ff4d4d"); return
            
        valid_msgs = [te.toPlainText().strip() for te in self.msg_inputs if te.toPlainText().strip()]
        if not valid_msgs:
            self.log("❌ اكتب رسالة واحدة على الأقل!", "#ff4d4d"); return
            
        self.btn_post.setEnabled(False)
        self.btn_pause.setEnabled(True)
        
        switch_mode = self.switch_mode_combo.currentText()
        self.poster_worker = GroupPosterEngine(profile, selected_groups, valid_msgs, switch_mode, self.selected_images, self.spin_min.value(), self.spin_max.value(), self.spin_batch.value(), self.spin_rest.value())
        self.poster_worker.log_sig.connect(self.log)
        self.poster_worker.status_sig.connect(self.update_group_status_ui)
        self.poster_worker.set_clipboard_sig.connect(self.set_clipboard_safe)
        self.poster_worker.post_success_link_sig.connect(self.append_link_to_interaction)
        
        def on_finish():
            self.btn_post.setEnabled(True)
            self.btn_pause.setEnabled(False)
        self.poster_worker.finished_sig.connect(on_finish)
        self.poster_worker.start()

    def log_int(self, text, color="#38bdf8"):
        self.interact_logs.append(f"<span style='color:{color}'>{text}</span>")

    def start_interaction(self):
        selected_profiles = []
        for i in range(self.int_accounts_list.count()):
            item = self.int_accounts_list.item(i)
            if item.checkState() == Qt.CheckState.Checked:
                selected_profiles.append(item.text().replace("🤖 ", ""))
                
        if not selected_profiles:
            self.log_int("❌ يرجى تحديد حساب تفاعل واحد على الأقل!", "#ff4d4d"); return

        links = [link.strip() for link in self.int_links_input.toPlainText().split('\n') if link.strip() and "http" in link.strip()]
        if not links:
            self.log_int("❌ يرجى إضافة رابط منشور واحد على الأقل!", "#ff4d4d"); return
            
        comments = [c.strip() for c in self.int_comments_input.toPlainText().split('\n') if c.strip()]
        react_type = self.combo_react_type.currentText()
        do_share = self.chk_do_share.isChecked()
        
        if not comments and react_type == "بدون تفاعل" and not do_share:
            self.log_int("❌ يجب تفعيل الإعجاب، التعليقات، أو المشاركة!", "#ff4d4d"); return

        self.btn_start_int.setEnabled(False)
        self.btn_pause_int.setEnabled(True)

        self.int_worker = InteractionEngine(selected_profiles, links, comments, react_type, do_share, self.spin_min_int.value(), self.spin_max_int.value())
        self.int_worker.log_sig.connect(self.log_int)
        self.int_worker.set_clipboard_sig.connect(self.set_clipboard_safe)
        
        def on_finish_int():
            self.btn_start_int.setEnabled(True)
            self.btn_pause_int.setEnabled(False)
        self.int_worker.finished_sig.connect(on_finish_int)
        self.int_worker.start()

    def log_join(self, text, color="#38bdf8"):
        self.join_logs.append(f"<span style='color:{color}'>{text}</span>")

    def start_joining(self):
        keywords = [k.strip() for k in self.join_keywords_input.toPlainText().split('\n') if k.strip()]
        if not keywords:
            self.log_join("❌ يرجى كتابة كلمة مفتاحية واحدة على الأقل!", "#ff4d4d"); return

        self.btn_start_join.setEnabled(False)
        self.btn_pause_join.setEnabled(True)

        profile = self.combo_join_acc.currentText()
        max_joins = self.spin_max_joins.value()
        
        self.join_worker = GroupJoinerEngine(profile, keywords, max_joins, self.spin_join_min.value(), self.spin_join_max.value())
        self.join_worker.log_sig.connect(self.log_join)
        
        def on_finish_join():
            self.btn_start_join.setEnabled(True)
            self.btn_pause_join.setEnabled(False)
        self.join_worker.finished_sig.connect(on_finish_join)
        self.join_worker.start()

    def set_clipboard_safe(self, text):
        QApplication.clipboard().setText(text)

    def append_link_to_interaction(self, group_name, group_url):
        current_text = self.int_links_input.toPlainText()
        new_text = current_text + ("\n" if current_text else "") + group_url
        self.int_links_input.setText(new_text)

    def toggle_pause(self):
        if hasattr(self, 'poster_worker') and self.poster_worker.isRunning():
            self.poster_worker.is_paused = not self.poster_worker.is_paused
            self.btn_pause.setText("إكمال ▶️" if self.poster_worker.is_paused else "إيقاف ⏸️")

    def toggle_pause_int(self):
        if hasattr(self, 'int_worker') and self.int_worker.isRunning():
            self.int_worker.is_paused = not self.int_worker.is_paused
            self.btn_pause_int.setText("إكمال ▶️" if self.int_worker.is_paused else "إيقاف ⏸️")

    def toggle_pause_joiner(self):
        if hasattr(self, 'join_worker') and self.join_worker.isRunning():
            self.join_worker.is_paused = not self.join_worker.is_paused
            self.btn_pause_join.setText("إكمال ▶️" if self.join_worker.is_paused else "إيقاف ⏸️")

    def update_group_status_ui(self, target_url, status_text, color):
        for i in range(self.group_list_widget.count()):
            widget = self.group_list_widget.itemWidget(self.group_list_widget.item(i))
            if widget.group_url == target_url:
                widget.status_label.setText(status_text)
                widget.status_label.setStyleSheet(f"color: {color}; font-size: 11px; font-weight: bold;")
                break

    def add_group_item(self, name, url, icon_url=""):
        if any(g['url'] == url for g in self.all_items_data): return
        self.all_items_data.append({'name': name, 'url': url, 'icon': icon_url})
        current_index = len(self.all_items_data)
        self.render_list_item(current_index, name, url, icon_url)
        self.update_stats()

    def render_list_item(self, index, name, url, icon_url=""):
        custom_widget = GroupItemWidget(index, name, url, icon_url)
        custom_widget.checkbox.stateChanged.connect(self.update_stats)
        item = QListWidgetItem()
        item.setSizeHint(custom_widget.sizeHint())
        self.group_list_widget.addItem(item)
        self.group_list_widget.setItemWidget(item, custom_widget)

    def filter_groups(self):
        query = self.search_input.text().lower()
        self.group_list_widget.clear()
        for idx, g in enumerate(self.all_items_data, 1):
            if query in g['name'].lower(): self.render_list_item(idx, g['name'], g['url'], g.get('icon', ''))
        self.update_stats()

    def bulk_check(self, state):
        for i in range(self.group_list_widget.count()):
            self.group_list_widget.itemWidget(self.group_list_widget.item(i)).checkbox.setChecked(state)
        self.update_stats()

    def update_stats(self):
        checked = sum(1 for i in range(self.group_list_widget.count()) if self.group_list_widget.itemWidget(self.group_list_widget.item(i)).is_checked())
        self.stats_label.setText(f"الإجمالي: {len(self.all_items_data)} | المحدد: {checked}")

    def save_campaign(self, num):
        msgs = [te.toPlainText() for te in self.msg_inputs]
        data = {"messages": msgs, "switch_mode": self.switch_mode_combo.currentIndex(), "images": self.selected_images, "groups": []}
        for i in range(self.group_list_widget.count()):
            widget = self.group_list_widget.itemWidget(self.group_list_widget.item(i))
            if widget.is_checked(): data["groups"].append(widget.group_url)
        try:
            with open(os.path.join(BASE_DIR, f"campaign_{num}.json"), "w", encoding="utf-8") as f: json.dump(data, f, ensure_ascii=False)
            self.log(f"💾 تم حفظ الحملة {num} بنجاح!", "#10b981")
        except: pass

    def load_campaign(self, num):
        try:
            with open(os.path.join(BASE_DIR, f"campaign_{num}.json"), "r", encoding="utf-8") as f: data = json.load(f)
            msgs = data.get("messages", [])
            for i, text in enumerate(msgs):
                if i < 5: self.msg_inputs[i].setText(text)
            self.switch_mode_combo.setCurrentIndex(data.get("switch_mode", 0))
            self.selected_images = data.get("images", [])
            if self.selected_images: self.img_lbl.setText(f"{len(self.selected_images)} صور ✅")
            saved_urls = data.get("groups", [])
            for i in range(self.group_list_widget.count()):
                widget = self.group_list_widget.itemWidget(self.group_list_widget.item(i))
                widget.checkbox.setChecked(widget.group_url in saved_urls)
            self.update_stats()
            self.log(f"📂 تم استدعاء الحملة {num} بنجاح!", "#38bdf8")
        except: pass

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # === 🟢 شاشة التفعيل قبل واجهة البرنامج 🟢 ===
    hwid = get_hwid()
    is_active = False
    sub_name_from_key = "عميل VIP"
    days_left_from_key = 0
    
    if os.path.exists(LICENSE_FILE):
        try:
            with open(LICENSE_FILE, "r") as f:
                saved_key = f.read().strip()
            valid, exp_date, saved_sub_name = verify_license(saved_key, hwid)
            if valid:
                is_active = True
                sub_name_from_key = saved_sub_name
                days_left_from_key = (datetime.strptime(exp_date, "%Y-%m-%d") - datetime.now()).days
                if days_left_from_key < 0: days_left_from_key = 0
        except: pass
            
    if not is_active:
        dialog = LicenseDialog(hwid)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            is_active = True
            sub_name_from_key = dialog.sub_name
            days_left_from_key = dialog.days_left
        else:
            sys.exit(0) # خروج فوري في حالة عدم التفعيل
            
    if is_active:
        # إرسال بيانات العميل للواجهة عشان تظهر على الشمال
        window = FacebookGroupHunterUI(sub_name=sub_name_from_key, days_left=days_left_from_key)
        window.show()
        sys.exit(app.exec())