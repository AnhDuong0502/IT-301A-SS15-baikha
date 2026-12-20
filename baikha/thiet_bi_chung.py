def shared_devices(logins, limit):
    if limit < 2:
        raise ValueError("Ngưỡng phải từ 2 trở lên")
    seen_pairs = set()
    accounts_by_device = {}
    for account, device in logins:
        acc = account.strip().upper()
        dev = device.strip().upper()
        pair = (acc, dev)
        if pair not in seen_pairs:
            seen_pairs.add(pair)
            accounts_by_device.setdefault(dev, []).append(acc)
    return {dev: accs for dev, accs in accounts_by_device.items() if len(accs) >= limit}


def suspicious_accounts(logins, limit):
    shared = shared_devices(logins, limit)
    seen_accounts = set()
    result = []
    for accounts in shared.values():
        for acc in accounts:
            if acc not in seen_accounts:
                seen_accounts.add(acc)
                result.append(acc)
    return result


def alert_lines(logins, limit):
    shared = shared_devices(logins, limit)
    if not shared:
        return ["Không có thiết bị đáng ngờ"]
    return [f"Thiết bị {dev}: {len(accs)} tài khoản ({', '.join(accs)})" for dev, accs in shared.items()]


if __name__ == "__main__":
    logins = [("KH001", "dev-a1"), ("KH002", "DEV-B7"), ("KH003", "DEV-A1"), ("KH001", "DEV-A1"),
              ("KH004", "DEV-A1 "), ("KH005", "DEV-C3"), ("KH002", "DEV-C3"), ("kh006", "DEV-B7"), ("KH005", "DEV-B7")]
    for line in alert_lines(logins, 3):
        print(line)
    print("Khóa khuyến mãi (ngưỡng 2):", suspicious_accounts(logins, 2))
    try:
        shared_devices(logins, 1)
    except ValueError as error:
        print("Ngưỡng 1:", error)
