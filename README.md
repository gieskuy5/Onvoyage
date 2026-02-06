# ONVOYAGE Auto Register Bot

An automated registration and daily check-in bot for [ONVOYAGE](https://app.onvoyage.ai/?ref=v_18600625) using Twitter OAuth2 authentication.

## 🚀 Features

- **Automated Twitter OAuth2 Authentication** - Seamless login via Twitter credentials
- **Auto Registration** - Automatically registers accounts on ONVOYAGE platform
- **Daily Check-in** - Performs daily check-ins to earn rewards
- **Referral Code Support** - Apply invite codes during registration
- **Multi-Account Support** - Process multiple Twitter accounts from a single file
- **Browser Fingerprint Simulation** - Generates unique fingerprints per account for enhanced security
- **Detailed Logging** - Clear status updates for each account processed

## 📋 Prerequisites

- Python 3.7+
- `requests` library

## 📦 Installation

1. Clone or download this repository

2. Install the required dependencies:
   ```bash
   pip install requests
   ```

## ⚙️ Configuration

### Account File (`auth.txt`)

Create an `auth.txt` file in the same directory as `bot.py` with your Twitter account credentials:

```
auth_token|ct0
auth_token:ct0
```

**Supported formats:**
- Pipe separator: `auth_token|ct0`
- Colon separator: `auth_token:ct0`

**Example:**
```
abc123token456|xyz789ct0token012
def456token789:uvw123ct0token456
```

> **Note:** You can find `auth_token` and `ct0` from your browser cookies when logged into Twitter/X.

### Referral Code (Optional)

You can set a referral/invite code in two ways:

1. **Hardcoded in script:** Edit the `REFERRAL_CODE` variable at the top of `bot.py`:
   ```python
   REFERRAL_CODE = "v_18600625"  # Your invite code
   ```

2. **Interactive prompt:** Leave `REFERRAL_CODE` empty and enter the code when prompted.

## 🖥️ Usage

Run the bot:

```bash
python bot.py
```

### Output Example

```
  ___   ____   __ __   ___   __ __   ____   ____    ___ 
 /   \ |    \ |  |  | /   \ |  |  | /    | /    |  /  _]
|     ||  _  ||  |  ||     ||  |  ||  o  ||   __| /  [_ 
|  O  ||  |  ||  |  ||  O  ||  ~  ||     ||  |  ||    _]
|     ||  |  ||  :  ||     ||___, ||  _  ||  |_ ||   [_ 
|     ||  |  | \   / |     ||     ||  |  ||     ||     |
 \___/ |__|__|  \_/   \___/ |____/ |__|__||___,_||_____|

[i] Loaded 3 account(s)
[?] Invite code : v_12345678

[1/3] Processing... (FP: a1b2c3d4e5f6)
    → ✓ Twitter | ✓ Login | ✓ Onboard | ✓ Check-in (+10 pts)
    → User: swiftexplorer4521 | Status: active
    → Wallets: Ethereum: 0x1234ab**...89cdef | Solana: 7nX4k2**...p9sTz1
    → SUCCESS ✓
    → Waiting 4.2s...

[2/3] Processing... (FP: b2c3d4e5f6g7)
    → ✓ Twitter | ✓ Login | ○ Already onboarded | ○ Check-in done
    → User: bravewanderer8712 | Status: active
    → SUCCESS ✓

╔════════════════════════════════════════════════════════╗
║  SUMMARY: ✓ 2 Success | ✗ 0 Failed | Total: 2
╚════════════════════════════════════════════════════════╝
```

## 📁 File Structure

```
ONVOYAGE/
├── bot.py          # Main bot script
├── auth.txt        # Twitter account credentials
└── README.md       # This file
```

## 🔧 How It Works

1. **Load Accounts** - Reads Twitter credentials from `auth.txt`
2. **Generate Fingerprint** - Creates unique browser fingerprint for each account
3. **Twitter OAuth2** - Authenticates with Twitter and gets authorization code
4. **ONVOYAGE Login** - Uses the authorization code to login to ONVOYAGE
5. **Onboarding** - Completes new user onboarding with optional referral code
6. **Daily Check-in** - Performs check-in to earn reward points
7. **Profile Retrieval** - Gets user profile including wallet addresses

## ⚠️ Disclaimer

This bot is for educational purposes only. Use at your own risk. The developers are not responsible for any account bans, suspensions, or other consequences resulting from the use of this tool.

## 📝 Notes

- The bot includes random delays between accounts (3-6 seconds) to avoid rate limiting
- Each account gets a unique browser fingerprint (User-Agent, screen resolution)
- The bot supports both new registrations and existing account check-ins

## 🔗 Links

- ONVOYAGE Platform: https://app.onvoyage.ai
- Telegram Channel: https://t.me/MDFKOfficial

## 📄 License

This project is provided as-is without warranty. Feel free to modify and use for personal purposes.
