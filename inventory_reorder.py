import csv
from datetime import datetime


def read_stock_file(file_path):
    """Read the CSV file and return a list of dictionaries."""
    items = []

    try:
        with open(file_path, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)

            for row in reader:
                try:
                    qty = int(row['quantity']) if row['quantity'].strip() else 0
                except:
                    qty = 0

                try:
                    threshold = int(row['reorder_threshold']) if row['reorder_threshold'].strip() else 0
                except:
                    threshold = 0

                item = {
                    'sku': row.get('sku', '').strip(),
                    'name': row.get('item_name', '').strip(),
                    'quantity': qty,
                    'threshold': threshold
                }
                items.append(item)

    except FileNotFoundError:
        print(f"Error: Could not find the file '{file_path}'")
        return []
    except Exception as e:
        print(f"Error while reading file: {e}")
        return []

    return items


def get_restock_items(items):
    """Check each item and return list of items that need restocking."""
    restock_list = []

    for item in items:
        qty = item['quantity']
        threshold = item['threshold']

        if threshold <= 0:
            continue

        if qty < threshold:
            if qty <= threshold * 0.25:
                priority = "CRITICAL"
            else:
                priority = "LOW"

            suggested = int(threshold * 1.5) - qty
            if suggested < 0:
                suggested = threshold - qty

            restock_list.append({
                'sku': item['sku'],
                'name': item['name'],
                'quantity': qty,
                'threshold': threshold,
                'priority': priority,
                'suggested_order': suggested
            })

    return restock_list


def print_report(restock_list):
    """Print a clean restock report."""
    print("\n" + "=" * 65)
    print("           INVENTORY REORDER ALERT REPORT")
    print(f"           Date: {datetime.now().strftime('%d-%b-%Y %H:%M')}")
    print("=" * 65)

    if not restock_list:
        print("\nAll items are in stock. No restock needed.\n")
        return

    print(f"\n{'SKU':<12} {'Item Name':<25} {'Qty':>5} {'Min':>5} {'Priority':<10} {'Order':>6}")
    print("-" * 65)

    for item in restock_list:
        print(f"{item['sku']:<12} {item['name']:<25} {item['quantity']:>5} "
              f"{item['threshold']:>5} {item['priority']:<10} {item['suggested_order']:>6}")

    print("-" * 65)
    print(f"Total items to restock: {len(restock_list)}")
    print("=" * 65)


def save_report(restock_list, output_file="restock_report.csv"):
    """Save the restock list to a new CSV file."""
    if not restock_list:
        return

    fieldnames = ['sku', 'name', 'quantity', 'threshold', 'priority', 'suggested_order']

    with open(output_file, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(restock_list)

    print(f"\nReport saved as: {output_file}")


def print_email_alert(restock_list):
    """Print a simple simulated email alert."""
    if not restock_list:
        return

    print("\n----- Simulated Email Alert -----")
    print(f"Subject: Restock Alert - {len(restock_list)} items need attention\n")
    print("Hi Team,")
    print("The following items are running low and need to be reordered:\n")

    for item in restock_list:
        print(f"- {item['name']} ({item['sku']}) | Current: {item['quantity']} | "
              f"Min: {item['threshold']} | Priority: {item['priority']} | "
              f"Suggested Order: {item['suggested_order']}")

    print("\nPlease take necessary action.")
    print("Thanks")
    print("-------------------------------")


# ------------------ Main ------------------
if __name__ == "__main__":
    stock_data = read_stock_file("stock_data.csv")

    if stock_data:
        items_to_restock = get_restock_items(stock_data)
        print_report(items_to_restock)
        save_report(items_to_restock)
        print_email_alert(items_to_restock)