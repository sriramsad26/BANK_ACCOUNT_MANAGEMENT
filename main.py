from datetime import datetime

ACC_FILE, TX_FILE, MIN_BAL = "accounts.txt", "transactions.txt", 500.0

def load_accounts():
    accs = {}
    try:
        for line in open(ACC_FILE):
            p = line.strip().split("|")
            if len(p) == 4:
                accs[p[0]] = {"name": p[1], "mobile": p[2], "bal": float(p[3])}
    except FileNotFoundError:
        pass
    return accs

def save_accounts(accs):
    with open(ACC_FILE, "w") as f:
        for k, v in accs.items():
            f.write(f"{k}|{v['name']}|{v['mobile']}|{v['bal']:.2f}\n")

def log_tx(acc_no, tx_type, amt, bal):
    dt = datetime.now().strftime("%d-%m-%Y")
    with open(TX_FILE, "a") as f:
        f.write(f"{acc_no}|{dt}|{tx_type}|{amt:.2f}|{bal:.2f}\n")

def next_acc_no(accs):
    nums = [int(k[3:]) for k in accs if k.startswith("ACC") and k[3:].isdigit()]
    return f"ACC{max(nums) + 1 if nums else 1001}"

def withdraw_amt(accs, acc_no, amt):
    bal = accs[acc_no]["bal"]
    if amt <= 0 or bal - amt < MIN_BAL:
        print("Error: balance cannot go below Rs. 500.")
        print(f"You can withdraw at most Rs. {max(0.0, bal - MIN_BAL):.2f}")
        return False
    accs[acc_no]["bal"] = bal - amt
    log_tx(acc_no, "WITHDRAW", amt, accs[acc_no]["bal"])
    return True

def main():
    accs = load_accounts()
    while True:
        print("\n===== BANK MENU =====")
        print("1. Open account   2. Deposit      3. Withdraw")
        print("4. Transfer       5. Mini statement 6. List accounts   0. Exit")
        ch = input("Enter choice: ").strip()

        if ch == "1":
            name = input("Holder name: ").strip()
            mob = input("10-digit mobile: ").strip()
            dep = float(input("Opening deposit: "))
            if len(mob) != 10 or not mob.isdigit() or dep < MIN_BAL:
                print("Invalid mobile or deposit (< Rs. 500)."); continue
            acc_no = next_acc_no(accs)
            accs[acc_no] = {"name": name, "mobile": mob, "bal": dep}
            save_accounts(accs); log_tx(acc_no, "DEPOSIT", dep, dep)
            print(f"Created {acc_no}. Balance: Rs. {dep:.2f}")

        elif ch == "2":
            acc = input("Account number: ").strip()
            amt = float(input("Amount to deposit: "))
            if acc not in accs or amt <= 0: print("Invalid input."); continue
            accs[acc]["bal"] += amt
            save_accounts(accs); log_tx(acc, "DEPOSIT", amt, accs[acc]["bal"])
            print(f"New balance: Rs. {accs[acc]['bal']:.2f}")

        elif ch == "3":
            acc = input("Account number: ").strip()
            if acc not in accs: print("Account not found."); continue
            amt = float(input("Amount to withdraw: "))
            if withdraw_amt(accs, acc, amt):
                save_accounts(accs)
                print(f"Withdrawn Rs. {amt:.2f}. New balance: Rs. {accs[acc]['bal']:.2f}")

        elif ch == "4":
            src, dst = input("From acc: ").strip(), input("To acc: ").strip()
            amt = float(input("Amount: "))
            if src not in accs or dst not in accs or src == dst:
                print("Invalid accounts."); continue
            if withdraw_amt(accs, src, amt):
                accs[dst]["bal"] += amt
                log_tx(dst, "TRANSFER_IN", amt, accs[dst]["bal"])
                save_accounts(accs)
                print("Transfer done.")

        elif ch == "5":
            acc = input("Account number: ").strip()
            try:
                rows = [l.strip().split("|") for l in open(TX_FILE) if l.startswith(acc + "|")]
                for r in rows[-5:]:
                    print(f"{r[1]} | {r[2]} | {r[3]} | Bal: {r[4]}")
            except FileNotFoundError:
                print("No transactions.")

        elif ch == "6":
            for k, v in sorted(accs.items(), key=lambda x: x[1]["bal"], reverse=True):
                print(f"{k} | {v['name']} | {v['mobile']} | Rs. {v['bal']:.2f}")
            print(f"Total bank money: Rs. {sum(v['bal'] for v in accs.values()):.2f}")

        elif ch == "0":
            break

main()
