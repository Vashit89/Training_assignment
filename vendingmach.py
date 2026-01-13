import threading
from collections import defaultdict

class Insufficientbalance(Exception):
    pass
class Nostock(Exception):
    pass
class Invaliddenomination(Exception):
    pass

class Product:
    def __init__(self,name,price,quantity):
        self.name=name
        self.price=price
        self.quantity=quantity

    def reduce_stocks(self):
        if self.quantity<=0:
            raise Nostock(f"{self.name} is out of stock")
        self.quantity-=1

class Inventory:
    def __init__(self):
        self.products={}

    def add_prod(self,product):
        self.products[product.name]=product

    def get_prod(self,name):
        if name not in self.products:
            raise Nostock("No Product")
        return self.products[name]
    
class MoneyManager:
    def __init__(self):
        self.cash=defaultdict(int)
        self.accepted={1,2,5,10,20,50,100}

    def add_money(self,amount):
        if amount not in self.accepted:
            raise Invaliddenomination("Invalid Denomination")
        self.cash[amount]+=1

    def get_total(self):
        return sum(k*v for k,v in self.cash.items())
    
    def reset(self):
        self.cash.clear()

class VendingMachine:
    def __init__(self):
        self.inventory=Inventory()
        self.moneymanager=MoneyManager()
        self.curr_balance=0
        self.lock=threading.Lock()
    
    def InsertMoney(self,amount):
        self.moneymanager.add_money(amount)
        self.curr_balance+=amount
    
    def Buy(self,product_name):
        with self.lock:
            product=self.inventory.get_prod(product_name)

            if self.curr_balance<product.price:
                raise Insufficientbalance("Not enough money")
            
            product.reduce_stocks()

            change=self.curr_balance-product.price
            self.curr_balance=0
            self.moneymanager.reset()

            return f"Dispensed {product.name}. Change: {change}"
    
    def restock(self,name,quantity):
        if name not in self.inventory.products:
            raise Nostock(f"Product '{name}' not found")
        self.inventory.products[name].quantity+=quantity


    def collect_cash(self):
        total=self.moneymanager.get_total()
        self.moneymanager.reset()
        return total
    
def user(vm,money,product):
    try:
        vm.InsertMoney(money)
        print(vm.Buy(product))
    except Exception as e:
        print("Error:", e)

if __name__=="__main__":
    vm=VendingMachine()

    vm.inventory.add_prod(Product("coke",30,3))
    vm.inventory.add_prod(Product("chips",20,2))
    vm.inventory.add_prod(Product("water",15,3))
    
    
    t1=threading.Thread(target=user, args=(vm,50,"coke"))
    t2=threading.Thread(target=user, args=(vm,50,"water"))
    t3=threading.Thread(target=user, args=(vm,100,"chips"))

    t1.start()
    t2.start()
    t3.start()

    t1.join()
    t2.join()
    t3.join()
    




    