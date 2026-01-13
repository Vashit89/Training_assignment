def analyze_cart(cart: str) -> dict:
    
    #handle empty input
    if not cart or cart.strip()=="":
        return {}
    
    #normalise
    cart=cart.lower()

    #extract
    items= cart.split()

    #set of unique items
    unique_item=set(items)

    #count quantities
    cnt={}
    for item in items:
        cnt[item]=cnt.get(item,0)+1

    #stats
    total_item=len(items)
    unique_cnt=len(unique_item)
    most_common=max(cnt,key=cnt.get)
    least_common=min(cnt,key=cnt.get)

    #results
    return{
        "items" : items ,
        "Unique_items" : unique_item,
        "total_items" : total_item,
        "items_count" : cnt,
        "most_common" : most_common,
        "least_common" : least_common       
    }

if __name__=="__main__":
    cart = "Apple Banana apple Orange banana apple"
    #print(analyze_cart(cart))
    result=analyze_cart(cart)

    print("Results: ")
    for key,value in result.items():
        print(f"{key} : {value}\n")

    print("Empty cart") 
    print(analyze_cart(""))