# Creativity: Added custom receipt layout formatting and printed a 15% off coupon for a randomly selected item from the customer's order.
import csv
import random
from datetime import datetime

REQUEST_CODE_INDEX = 0
REQUEST_QUANTITY_INDEX = 1
PRODUCT_ID_INDEX = 0
PRODUCT_NAME_INDEX = 1
PRODUCT_PRICE_INDEX = 2

def read_dictionary(filename, key_column_index):
    dictionary = {}
    
    with open(filename, "rt") as csv_file:
        reader = csv.reader(csv_file)
        next(reader)
        
        for row_list in reader:
            key = row_list[key_column_index]
            dictionary[key] = row_list
    return dictionary

def  main():
    try:
        product_dict = read_dictionary("products.csv", PRODUCT_ID_INDEX)
        with open("request.csv", "rt") as csv_file:
            reader = csv.reader(csv_file)
            next(reader)
            
            total_items = 0
            sub_total_items = 0
            ordered_products = []
            current_time = datetime.now()            
            
            print("-" * 55)
            print("                     CheckOut Store")
            print(f"                {current_time:%a %b %d %H:%M:%S %Y}")
            print("-"* 55)
            
            for row in reader:
                request_code = row[REQUEST_CODE_INDEX]
                request_quantity = row[REQUEST_QUANTITY_INDEX]
                product_info = product_dict[request_code]
                item_name = product_info[PRODUCT_NAME_INDEX]
                item_price = float(product_info[PRODUCT_PRICE_INDEX])
                ordered_products.append(item_name)
                
                total_items += int(request_quantity)
                sub_total_items += int(request_quantity) * item_price
                
                print(f"{item_name:<20} | x{request_quantity:<3} | ${item_price:>6.2f}\n")
            
            if ordered_products:
                coupon = random.choice(ordered_products)
                print("-" * 55)
                print(f"COUPON: 15% off your next purchase of {coupon}!")
            
            tax = sub_total_items * 0.06
            total = sub_total_items + tax
            
            print("-" * 55)
            print(f"Items:       - - - - - - - -   {total_items}")
            print(f"Subtotal:    - - - - - - - -   ${sub_total_items:.2f}")
            print(f"Tax (6%):    - - - - - - - -   ${tax:.2f}")
            print(f"Total:       - - - - - - - -   ${total:.2f}")
            print("-" * 55)
            print("Thank you for shopping at CheckOut Store!\n")
    
    except FileNotFoundError as not_found_err:
        print(f"Error: missing file - {not_found_err}")
    except PermissionError as perm_err:
        print(f"Error: permission denied - {perm_err}")
    except KeyError as key_err:
        print(f"Error: unknown product id in the request.csv file {key_err}")
    return 0

if __name__ == "__main__":
    main()