"""
ONVOYAGE Auto Register Bot
Menggunakan Twitter OAuth2 untuk registrasi otomatis
"""

import requests
import re
import time
import random
import hashlib
import string
from urllib.parse import urlencode, parse_qs, urlparse

# ==================== CONFIGURATION ====================

REFERRAL_CODE = ""  # Kosongkan jika tidak pakai referral (format: v_18600625)

# ONVOYAGE Configuration
CLIENT_ID = "WFVrTEdYOFJUNHk0NnVHUXowZGc6MTpjaQ"
REDIRECT_URI = "https://app.onvoyage.ai/auth/callback/x"
SCOPE = "users.read tweet.read offline.access"
CODE_CHALLENGE = "challenge"
CODE_CHALLENGE_METHOD = "plain"

# API Endpoints
ONVOYAGE_BACKEND = "https://onvoyage-backend-954067898723.us-central1.run.app"

# ==================== HELPER FUNCTIONS ====================

def generate_fingerprint(account_index: int) -> dict:
    """Generate unique browser fingerprint per account"""
    seed = f"onvoyage_{account_index}_{time.time()}"
    hash_val = hashlib.md5(seed.encode()).hexdigest()
    
    screen_resolutions = [
        (1920, 1080), (1366, 768), (1440, 900), 
        (1536, 864), (2560, 1440), (1680, 1050)
    ]
    
    user_agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36 Edg/144.0.0.0",
    ]
    
    screen = screen_resolutions[int(hash_val[:2], 16) % len(screen_resolutions)]
    user_agent = user_agents[int(hash_val[2:4], 16) % len(user_agents)]
    
    return {
        "user_agent": user_agent,
        "screen_width": screen[0],
        "screen_height": screen[1],
        "fp_hash": hash_val[:12]
    }

def generate_state() -> str:
    """Generate random state for OAuth2"""
    return f"v_{random.randint(10000000, 99999999)}"

def generate_random_username() -> str:
    """Generate random username for onboarding"""
    adjectives = ["happy", "cool", "swift", "brave", "bright", "calm", "eager"]
    nouns = ["traveler", "voyager", "explorer", "wanderer", "adventurer"]
    
    adj = random.choice(adjectives)
    noun = random.choice(nouns)
    num = random.randint(100, 9999)
    
    return f"{adj}{noun}{num}"

def load_accounts(filepath: str) -> list:
    """Load Twitter accounts from file"""
    accounts = []
    try:
        with open(filepath, 'r') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                    
                # Support both | and : separators
                if '|' in line:
                    parts = line.split('|')
                elif ':' in line:
                    parts = line.split(':')
                else:
                    continue
                    
                if len(parts) >= 2:
                    accounts.append({
                        "auth_token": parts[0].strip(),
                        "ct0": parts[1].strip()
                    })
    except FileNotFoundError:
        print(f"[!] File {filepath} tidak ditemukan!")
    
    return accounts

# ==================== TWITTER OAUTH CLASS ====================

class TwitterOAuth:
    BEARER_TOKEN = "AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA"
    
    def __init__(self, auth_token: str, ct0: str, fingerprint: dict):
        self.auth_token = auth_token
        self.ct0 = ct0
        self.fingerprint = fingerprint
        self.session = requests.Session()
        self._setup_session()
    
    def _setup_session(self):
        """Setup session with cookies and headers"""
        self.session.cookies.set("auth_token", self.auth_token, domain=".twitter.com")
        self.session.cookies.set("ct0", self.ct0, domain=".twitter.com")
        self.session.cookies.set("auth_token", self.auth_token, domain=".x.com")
        self.session.cookies.set("ct0", self.ct0, domain=".x.com")
        
        self.session.headers.update({
            "User-Agent": self.fingerprint["user_agent"],
            "Accept": "*/*",
            "Accept-Language": "en-US,en;q=0.9",
            "Cache-Control": "no-cache",
            "Pragma": "no-cache",
            "sec-ch-ua": '"Not(A:Brand";v="8", "Chromium";v="144", "Microsoft Edge";v="144"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"Windows"',
        })
    
    def get_authorization_code(self, state: str) -> str:
        """Get the OAuth authorization code"""
        
        auth_url = "https://twitter.com/i/api/2/oauth2/authorize"
        
        params = {
            "client_id": CLIENT_ID,
            "code_challenge": CODE_CHALLENGE,
            "code_challenge_method": CODE_CHALLENGE_METHOD,
            "redirect_uri": REDIRECT_URI,
            "response_type": "code",
            "scope": SCOPE,
            "state": state
        }
        
        headers = {
            "Authorization": f"Bearer {self.BEARER_TOKEN}",
            "X-Csrf-Token": self.ct0,
            "x-twitter-active-user": "yes",
            "x-twitter-auth-type": "OAuth2Session",
            "x-twitter-client-language": "en",
            "sec-fetch-dest": "empty",
            "sec-fetch-mode": "cors",
            "sec-fetch-site": "same-origin",
            "Referer": f"https://twitter.com/i/oauth2/authorize?response_type=code&client_id={CLIENT_ID}&redirect_uri={REDIRECT_URI}&scope={SCOPE.replace(' ', '%20')}&state={state}&code_challenge={CODE_CHALLENGE}&code_challenge_method={CODE_CHALLENGE_METHOD}",
        }
        
        try:
            response = self.session.get(auth_url, params=params, headers=headers, timeout=30)
            
            if response.status_code != 200:
                return None
            
            data = response.json()
            auth_code = data.get("auth_code")
            
            if not auth_code:
                return None
            
            return self._approve_authorization(auth_code, state)
            
        except Exception as e:
            return None
    
    def _approve_authorization(self, auth_code: str, state: str) -> str:
        """Approve the OAuth authorization"""
        
        approve_url = "https://twitter.com/i/api/2/oauth2/authorize"
        
        headers = {
            "Authorization": f"Bearer {self.BEARER_TOKEN}",
            "X-Csrf-Token": self.ct0,
            "Content-Type": "application/x-www-form-urlencoded",
            "x-twitter-active-user": "yes",
            "x-twitter-auth-type": "OAuth2Session",
            "x-twitter-client-language": "en",
            "sec-fetch-dest": "empty",
            "sec-fetch-mode": "cors",
            "sec-fetch-site": "same-origin",
            "Referer": f"https://twitter.com/i/oauth2/authorize?response_type=code&client_id={CLIENT_ID}&redirect_uri={REDIRECT_URI}&scope={SCOPE.replace(' ', '%20')}&state={state}&code_challenge={CODE_CHALLENGE}&code_challenge_method={CODE_CHALLENGE_METHOD}",
        }
        
        data = f"approval=true&code={auth_code}"
        
        try:
            response = self.session.post(approve_url, headers=headers, data=data, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                redirect_uri = result.get("redirect_uri", "")
                
                if redirect_uri:
                    parsed = urlparse(redirect_uri)
                    query_params = parse_qs(parsed.query)
                    if 'code' in query_params:
                        return query_params['code'][0]
            
            return None
            
        except Exception as e:
            return None

# ==================== ONVOYAGE API CLASS ====================

class OnvoyageAPI:
    def __init__(self, fingerprint: dict):
        self.fingerprint = fingerprint
        self.session = requests.Session()
        self.access_token = None
        self.user_info = None
        self._setup_session()
    
    def _setup_session(self):
        """Setup session headers"""
        self.session.headers.update({
            "User-Agent": self.fingerprint["user_agent"],
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "en-US,en;q=0.9",
            "Origin": "https://app.onvoyage.ai",
            "Referer": "https://app.onvoyage.ai/",
            "Content-Type": "application/json",
            "Cache-Control": "no-cache",
            "Pragma": "no-cache",
            "sec-ch-ua": '"Not(A:Brand";v="8", "Chromium";v="144", "Microsoft Edge";v="144"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"Windows"',
            "sec-fetch-dest": "empty",
            "sec-fetch-mode": "cors",
            "sec-fetch-site": "cross-site",
        })
    
    def login(self, twitter_code: str) -> bool:
        """Login to ONVOYAGE using Twitter OAuth code"""
        
        login_url = f"{ONVOYAGE_BACKEND}/api/v1/auth/login"
        
        payload = {
            "provider": "twitter",
            "code": twitter_code,
            "redirect_uri": REDIRECT_URI
        }
        
        try:
            response = self.session.post(login_url, json=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                
                if result.get("code") == 0:
                    data = result.get("data", {})
                    self.access_token = data.get("access_token")
                    self.user_info = data.get("user_info", {})
                    
                    self.session.headers.update({
                        "Authorization": f"Bearer {self.access_token}"
                    })
                    
                    return True
            return False
                
        except Exception as e:
            return False
    
    def onboard(self, invite_code: str = None) -> bool:
        """Complete onboarding with display name and invite code"""
        
        if not self.access_token:
            return False
        
        onboard_url = f"{ONVOYAGE_BACKEND}/api/v1/auth/onboard"
        display_name = generate_random_username()
        
        payload = {"display_name": display_name}
        
        if invite_code:
            payload["invite_code"] = invite_code
        
        try:
            response = self.session.post(onboard_url, json=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                if result.get("code") == 0:
                    self.user_info["display_name"] = display_name
                    return True
            return False
                
        except Exception as e:
            return False
    
    def get_profile(self) -> dict:
        """Get user profile"""
        
        if not self.access_token:
            return None
        
        profile_url = f"{ONVOYAGE_BACKEND}/api/v1/user/profile"
        
        try:
            response = self.session.get(profile_url, timeout=15)
            
            if response.status_code == 200:
                result = response.json()
                if result.get("code") == 0:
                    return result.get("data")
        except:
            pass
        
        return None
    
    def checkin(self) -> dict:
        """Daily check-in to earn rewards"""
        
        if not self.access_token:
            return None
        
        checkin_url = f"{ONVOYAGE_BACKEND}/api/v1/task/checkin"
        
        try:
            response = self.session.post(checkin_url, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                
                if result.get("code") == 0:
                    return result.get("data", {})
            return None
                
        except Exception as e:
            return None

# ==================== MAIN BOT CLASS ====================

class OnvoyageBot:
    def __init__(self, auth_token: str, ct0: str, account_index: int):
        self.auth_token = auth_token
        self.ct0 = ct0
        self.account_index = account_index
        self.fingerprint = generate_fingerprint(account_index)
        
        self.twitter_oauth = TwitterOAuth(auth_token, ct0, self.fingerprint)
        self.onvoyage_api = OnvoyageAPI(self.fingerprint)
    
    def register(self, invite_code: str = None) -> dict:
        """Main registration flow - returns result dict"""
        
        result = {
            "success": False,
            "twitter_auth": False,
            "login": False,
            "onboard": False,
            "checkin": None,
            "username": None,
            "status": None,
            "wallets": [],
            "error": None
        }
        
        # Step 1: Get authorization code from Twitter
        state = generate_state()
        auth_code = self.twitter_oauth.get_authorization_code(state)
        
        if not auth_code:
            result["error"] = "Twitter auth failed"
            return result
        
        result["twitter_auth"] = True
        time.sleep(random.uniform(1, 2))
        
        # Step 2: Login to ONVOYAGE
        if not self.onvoyage_api.login(auth_code):
            result["error"] = "Login failed"
            return result
        
        result["login"] = True
        result["username"] = self.onvoyage_api.user_info.get("display_name", "Unknown")
        time.sleep(random.uniform(0.5, 1.5))
        
        # Step 3: Complete onboarding
        result["onboard"] = self.onvoyage_api.onboard(invite_code)
        time.sleep(random.uniform(0.5, 1))
        
        # Step 4: Daily check-in
        checkin_data = self.onvoyage_api.checkin()
        if checkin_data:
            result["checkin"] = {
                "reward": checkin_data.get("reward", 0),
                "streak": checkin_data.get("streak_days", 0)
            }
        
        # Get profile info
        profile = self.onvoyage_api.get_profile()
        if profile:
            result["username"] = profile.get("display_name") or profile.get("username")
            result["status"] = profile.get("status")
            result["wallets"] = profile.get("wallets", [])
        
        result["success"] = True
        return result

# ==================== MAIN FUNCTION ====================

def main():
    # ASCII Art Banner
    banner = """
  ___   ____   __ __   ___   __ __   ____   ____    ___ 
 /   \\ |    \\ |  |  | /   \\ |  |  | /    | /    |  /  _]
|     ||  _  ||  |  ||     ||  |  ||  o  ||   __| /  [_ 
|  O  ||  |  ||  |  ||  O  ||  ~  ||     ||  |  ||    _]
|     ||  |  ||  :  ||     ||___, ||  _  ||  |_ ||   [_ 
|     ||  |  | \\   / |     ||     ||  |  ||     ||     |
 \\___/ |__|__|  \\_/   \\___/ |____/ |__|__||___,_||_____|
                                                        
                https://t.me/MDFKOfficial               
"""
    print(banner)
    
    # Load accounts
    accounts = load_accounts("auth.txt")
    
    if not accounts:
        print("[!] No accounts found in auth.txt!")
        print("    Format: auth_token|ct0 atau auth_token:ct0")
        return
    
    print(f"[i] Loaded {len(accounts)} account(s)")
    
    # Get invite code
    invite_code = REFERRAL_CODE
    if not invite_code:
        invite_input = input("[?] Invite code : ").strip()
        if invite_input:
            invite_code = invite_input
    else:
        print(f"[?] Invite code : {invite_code}")
    
    print("")
    
    # Process each account
    successful = 0
    failed = 0
    
    for idx, account in enumerate(accounts):
        acc_num = idx + 1
        
        try:
            bot = OnvoyageBot(
                auth_token=account['auth_token'],
                ct0=account['ct0'],
                account_index=idx
            )
            
            # Print account header
            print(f"[{acc_num}/{len(accounts)}] Processing... (FP: {bot.fingerprint['fp_hash']})")
            
            result = bot.register(invite_code)
            
            if result["success"]:
                successful += 1
                
                # Build status line
                status_parts = ["✓ Twitter", "✓ Login"]
                
                if result["onboard"]:
                    status_parts.append("✓ Onboard")
                else:
                    status_parts.append("○ Already onboarded")
                
                if result["checkin"]:
                    status_parts.append(f"✓ Check-in (+{result['checkin']['reward']} pts)")
                else:
                    status_parts.append("○ Check-in done")
                
                print(f"    → {' | '.join(status_parts)}")
                
                # Show profile info
                if result["username"]:
                    print(f"    → User: {result['username']} | Status: {result['status'] or 'active'}")
                
                # Show wallets on single line
                if result["wallets"]:
                    wallet_parts = []
                    for w in result["wallets"]:
                        chain = w.get("chain", "").title()
                        addr = w.get("address", "")
                        if addr:
                            wallet_parts.append(f"{chain}: {addr[:8]}**...{addr[-6:]}")
                    if wallet_parts:
                        print(f"    → Wallets: {' | '.join(wallet_parts)}")
                
                print(f"    → SUCCESS ✓")
            else:
                failed += 1
                print(f"    → FAILED: {result['error']}")
            
            # Delay between accounts
            if idx < len(accounts) - 1:
                delay = random.uniform(3, 6)
                print(f"    → Waiting {delay:.1f}s...\n")
                time.sleep(delay)
            else:
                print("")
                
        except Exception as e:
            failed += 1
            print(f"    → ERROR: {str(e)}\n")
    
    # Summary
    print("╔════════════════════════════════════════════════════════╗")
    print(f"║  SUMMARY: ✓ {successful} Success | ✗ {failed} Failed | Total: {len(accounts)}")
    print("╚════════════════════════════════════════════════════════╝")

if __name__ == "__main__":
    main()
