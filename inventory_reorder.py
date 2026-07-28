import csv
from datetime import datetime

def read_stock_file(file_path):
    items = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            
            for row in reader:
                # try to get quantity, if empty or bad just put 0
                try:
                    qty = int(row['quantity']) if row['quantity'].strip() != '' else 0
                except (ValueError, TypeError):
                    qty = 0
                
                try:
                    thresh = int(row['reorder_threshold']) if row['reorder_threshold'].strip() != '' else 0
                except (ValueError, TypeError):
                    thresh = 0
                
                item = {
                    'sku': row.get('sku', '').strip(),
                    'name': row.get('item_name', '').strip(),
                    'quantity': qty,
                    'threshold': thresh
                }
                items.append(item)
                
    except FileNotFoundError:
        print("Error: Could not find the file '" + file_path + "'")
        return []
    except Exception as e:
        print("Error while reading file:", e)
        return []
    
    return items


def get_restock_items(items):
    # check which items need restock
    restock_list = []
    
    for item in items:
        qty = item['quantity']
        threshold = item['threshold']
        
        if threshold <= 0:
            continue
        
        if qty < threshold:
            # decide priority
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
    print("\n" + "=" * 65)
    print("           INVENTORY REORDER ALERT REPORT")
    print("           Date: " + datetime.now().strftime('%d-%b-%Y %H:%M'))
    print("=" * 65)
    
    if len(restock_list) == 0:
        print("\nAll items are in stock. No restock needed.\n")
        return
    
    print(f"\n{'SKU':<12} {'Item Name':<25} {'Qty':>5} {'Min':>5} {'Priority':<10} {'Order':>6}")
    print("-" * 65)
    
    for item in restock_list:
        print(f"{item['sku']:<12} {item['name']:<25} {item['quantity']:>5} "
              f"{item['threshold']:>5} {item['priority']:<10} {item['suggested_order']:>6}")
    
    print("-" * 65)
    print("Total items to restock: " + str(len(restock_list)))
    print("=" * 65)


def save_report(restock_list, output_file="restock_report.csv"):
    if len(restock_list) == 0:
        return
    
    fieldnames = ['sku', 'name', 'quantity', 'threshold', 'priority', 'suggested_order']
    
    with open(output_file, 'w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for row in restock_list:
            writer.writerow(row)
    
    print("\nReport saved as: " + output_file)


def print_email_alert(restock_list):
    if len(restock_list) == 0:
        return
    
    print("\n----- Simulated Email Alert -----")
    print("Subject: Restock Alert - " + str(len(restock_list)) + " items need attention\n")
    print("Hi Team,")
    print("The following items are running low and need to be reordered:\n")
    
    for item in restock_list:
        print("- " + item['name'] + " (" + item['sku'] + ") | Current: " + str(item['quantity']) + 
              " | Min: " + str(item['threshold']) + " | Priority: " + item['priority'] + 
              " | Suggested Order: " + str(item['suggested_order']))
    
    print("\nPlease take necessary action.")
    print("Thanks")
    print("-------------------------------")


# main part
if __name__ == "__main__":
    stock_data = read_stock_file("stock_data.csv")
    
    if stock_data:
        items_to_restock = get_restock_items(stock_data)
        print_report(items_to_restock)
        save_report(items_to_restock)
        print_email_alert(items_to_restock)
