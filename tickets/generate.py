"""Synthetic IT support tickets. Every ticket is invented from templates.

Each category has several templates with slots. Templates are numbered so the
evaluation can hold out whole templates the model never saw (a harder, more
honest test than a random split of near-identical sentences).
"""
import random

CATEGORIES = ["access", "network", "hardware", "software", "sap", "email"]

T = {
 "access": [
  "I forgot my {pw} and cannot log in to {sys}",
  "my account is locked after too many login attempts, please unlock it",
  "need access to the {sys} shared folder for my team",
  "{pw} expired and the reset link for my account does not work",
  "new starter needs an account and login for {sys}",
  "cannot sign in to {sys}, it says the user account is disabled",
  "please reset my {pw}, I cannot access {sys}",
  "my login to {sys} is rejected even with the correct {pw}",
  "request access rights to {sys} for a new account",
  "account is locked again, I cannot log in this morning",
 ],
 "network": [
  "the vpn keeps disconnecting when I work from home",
  "wifi is very slow on the {fl} floor, the network drops often",
  "no internet connection at my desk since this morning",
  "cannot reach {sys}, the page times out on the network",
  "network drive is not mapped after restart, no connection",
  "ethernet port in meeting room {rm} has no network link",
  "vpn will not connect and the internet is slow",
  "wifi keeps dropping and I lose my network connection",
  "the connection to {sys} is very slow over the vpn",
  "no network in meeting room {rm}, wifi and ethernet both fail",
 ],
 "hardware": [
  "my laptop screen is flickering and sometimes goes black",
  "the keyboard has stopped working on my {dev}",
  "mouse is not detected on my {dev}, tried another usb port",
  "laptop battery drains within one hour",
  "docking station does not charge my {dev} or connect the monitor",
  "the monitor shows no signal after I plug it into the {dev}",
  "my {dev} will not turn on and the battery light is off",
  "keyboard keys are stuck on my {dev}, need a replacement",
  "screen on my {dev} is cracked, please replace the monitor",
  "usb ports on the {dev} do not work, mouse and keyboard are dead",
 ],
 "software": [
  "please install {app} on my computer",
  "{app} crashes every time I open a large file",
  "need the latest version of {app} for a project",
  "cannot update {app}, the installer fails with an error",
  "{app} license has expired and it asks me to activate the software",
  "excel freezes when I apply a filter to the sheet",
  "{app} will not open after the update, please reinstall",
  "I need {app} installed, the software is missing on my computer",
  "{app} shows an error on start and then crashes",
  "software update failed for {app}, the installer stops",
 ],
 "sap": [
  "getting an sap authorization error when I run {tc}",
  "goods receipt posting fails in {tc} with an sap message about the storage location",
  "I need sap access to the {mod} module for {tc}",
  "{tc} shows an sap error and the document is not saved",
  "cannot post the invoice in sap, the purchase order is blocked in {tc}",
  "the delivery cannot be created in {tc}, sap says the material is not extended",
  "sap {tc} gives an authorization message, I need the {mod} role",
  "posting in {tc} fails and the sap document is not created",
  "purchase order in {tc} has an sap error for the {mod} material",
  "I cannot run {tc} in sap, no authorization for the {mod} module",
 ],
 "email": [
  "outlook is not receiving new emails since yesterday",
  "I cannot send emails from outlook, they stay in the outbox",
  "mailbox is full and I need more space for my email",
  "calendar invites are not showing in my outlook mailbox",
  "need a shared mailbox for the {team} team email",
  "spam emails keep arriving in my inbox, how can I block them",
  "my outlook inbox does not update and new email is missing",
  "emails to the {team} mailbox bounce back",
  "outlook calendar and email will not sync on my phone",
  "cannot open attachments in outlook email, the mailbox shows an error",
 ],
}
SLOTS = {
 "pw": ["password", "pin", "passcode"],
 "sys": ["the intranet", "the portal", "the finance system", "the hr system"],
 "fl": ["second", "third", "fourth", "ground"],
 "rm": ["a", "b", "c", "2", "3"],
 "dev": ["laptop", "workstation", "notebook"],
 "app": ["Excel", "PowerPoint", "Teams", "Adobe Reader", "Chrome", "Zoom"],
 "tc": ["MIGO", "ME21N", "VA01", "MIRO", "VL01N", "MB51"],
 "mod": ["MM", "SD", "WM", "FI"],
 "team": ["sales", "planning", "warehouse", "finance"],
}
URGENT = ["urgent: ", "all users affected. ", "system is down. ", "production is stopped. ", "critical: "]
CALM = ["when you have time, ", "no rush, ", "low priority: ", "just a small question, ", "whenever possible, "]
NORMAL = ["", "", "hi, ", "hello team, ", "please help: "]
SOON = ["this is blocking my work. ", "need this today: ", "this affects my whole team. "]
PRIORITY = ["P1", "P2", "P3", "P4"]


def _fill(t, rng):
    for k, v in SLOTS.items():
        t = t.replace("{" + k + "}", rng.choice(v))
    return t


def _typo(s, trng, p):
    out = list(s)
    for i in range(1, len(out) - 1):
        if out[i].isalpha() and trng.random() < p:
            out[i], out[i + 1] = out[i + 1], out[i]
    return "".join(out)


def make(n=3000, seed=0, typo=0.0):
    """Return a list of dicts: text, category, priority, template (id)."""
    rng = random.Random(seed)
    trng = random.Random(seed + 10_000)  # separate stream so typos never change which tickets are drawn
    rows = []
    for _ in range(n):
        cat = rng.choice(CATEGORIES)
        ti = rng.randrange(len(T[cat]))
        r = rng.random()
        if r < 0.12:
            pre, pr = rng.choice(URGENT), "P1"
        elif r < 0.35:
            pre, pr = rng.choice(SOON), "P2"
        elif r < 0.75:
            pre, pr = rng.choice(NORMAL), "P3"
        else:
            pre, pr = rng.choice(CALM), "P4"
        text = pre + _fill(T[cat][ti], rng)
        if typo:
            text = _typo(text, trng, typo)
        rows.append({"text": text, "category": cat, "priority": pr, "template": f"{cat}:{ti}"})
    return rows
