import mysql.connector
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import datetime
from tabulate import tabulate
def generate_bill(customer_name, purchased_items, total_amount):
    filename = f"bill_{customer_name}_{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
    c = canvas.Canvas(filename, pagesize=A4)
    width, height = A4

    c.setFont("Helvetica-Bold", 16)
    c.drawString(200, height - 50, "Customer Bill")

    c.setFont("Helvetica", 12)
    c.drawString(50, height - 100, f"Customer Name: {customer_name}")
    c.drawString(50, height - 120, f"Date: {datetime.datetime.now().strftime('%d-%m-%Y %H:%M:%S')}")

    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, height - 160, "Medicine")
    c.drawString(250, height - 160, "Qty")
    c.drawString(350, height - 160, "Price")
    c.drawString(450, height - 160, "Total")

    y = height - 180
    c.setFont("Helvetica", 12)

    for item in purchased_items:
        name, qty, price = item
        c.drawString(50, y, name)
        c.drawString(250, y, str(qty))
        c.drawString(350, y, str(price))
        c.drawString(450, y, str(qty * price))
        y -= 20

    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, y - 20, f"Grand Total: Rs. {total_amount}")

    c.save()
    print(f"✅ Bill generated: {filename}")

    return filename
conn=mysql.connector.connect(host='#mysqlhost',user='#mysqlroot',password='#mysqlpassword',database='shop') #JSON
curr=conn.cursor()
a=0
while(a!=3):
    a=int(input("Press 1 to add items in inventory.\nPress 2 to take items from inventory.\nPress 3 to delete specific medicine from inventory.\nPress 4 to show inventory.\nPress 5 to calculate profit/loss per month.\nPress 6 to exit.\nEnter your choice: "))
    if a==1:
        choice=int(input("Enter 1 if you have entered for the first time otherwise enter 0: "))
        if choice==1:
            capital_amount=int(input("Enter starting amount:"))
            curr.execute("insert into bankings (account) values (%s)", (capital_amount,))
            conn.commit()
            print("insert items:\n")
            i=1
            ch=1
            while ch!=0:
                name=input("Enter name of Medicine: ")
                price=int(input("Enter price of Medicine: "))
                qty=int(input("Enter quantity of Medicine: "))
                qb = "INSERT INTO products (product_id, product_name, price, stock_quantity) VALUES (%s, %s, %s, %s)"
                values = (i, name, price, qty)
                curr.execute(qb, values)
                conn.commit()
                i+=1
                ch=int(input("Do you want to enter next item, enter 1 else 0: "))
        else:
            ch=1
            while ch!=0:
                curr.execute("select product_name,stock_quantity,price from products")
                medicine_name=input("Enter name of Medicine: ")
                names=curr.fetchall()
                flag=False
                for name in names:
                    if medicine_name==name[0]:
                        flag=True
                        qty=int(input("Enter quantity: "))
                        curr.execute("update products set stock_quantity=%s where product_name=%s",(name[1]+qty,name[0]))
                        conn.commit()
                        qb="insert into transactions(product_name,qty,unit_price,total_price,type) values(%s,%s,%s,%s,%s)"
                        values=(medicine_name,qty,name[2],qty*name[2],'Purchase')
                        curr.execute(qb, values)
                        conn.commit()
                        amount=qty*name[2]
                        curr.execute("select account from bankings")
                        total=curr.fetchone()[0]
                        if total>=amount:
                            curr.execute("update bankings set account=%s",(total-amount,)) 
                        else:
                            curr.execute("update bankings set account=%s",(0,))
                        conn.commit()
                if not flag:
                    print("This Medicine is not in your database.Please enter it as a new medicine:")
                ch=int(input("Enter 1 if you have ordered more medicines else 0:"))
            naya=int(input("Have you ordered any new Medicine,if Yes press 1 else 0:"))
            while naya==1:
                new_product_name=input("Enter name of Medicine:")
                price=int(input("Enter price of Medicine:"))
                qty=int(input("Enter quantity of Medicine:"))
                curr.execute("select count(product_id) from products")
                c=curr.fetchone()[0]
                qb = "INSERT INTO products (product_id, product_name, price, stock_quantity) VALUES (%s, %s, %s, %s)"
                values = (c+1, new_product_name, price, qty)
                curr.execute(qb, values)
                conn.commit()
                qb_transactions="insert into transactions(product_name,qty,unit_price,total_price,type) values(%s,%s,%s,%s,%s)"
                values=(new_product_name,qty,price,price*qty,'Purchase')
                curr.execute(qb_transactions,values)
                conn.commit()
                amount=qty*price
                curr.execute("select account from bankings")
                total=curr.fetchone()[0]
                curr.execute("update bankings set account=%s",(total-amount,))
                conn.commit()
                naya=int(input("Have you ordered any new Medicine,if Yes press 1 else 0:"))
    elif a==2:
        customer_name = input("Enter customer name: ")
        purchased_items = []
        grand_total = 0
        ch=1
        while ch:
            curr.execute("select product_name,stock_quantity,price from products")
            medicine_name=input("enter name of medicine:")
            names=curr.fetchall()
            flag=False
            for name in names:
                if medicine_name==name[0]:
                    flag=True
                    curr.execute("select product_name,price,stock_quantity from products where product_name=%s",(medicine_name,))
                    data=curr.fetchone()
                    qty=int(input("how much customer wants:"))
                    if qty<=data[2]:
                        consent=int(input("Does Customer Want if yes press 1 else 0:"))
                        if consent==1:
                            curr.execute("update products set stock_quantity=%s where product_name=%s",(data[2]-qty,medicine_name))
                            conn.commit()
                            qb="insert into transactions(product_name,qty,unit_price,total_price,type) values(%s,%s,%s,%s,%s)"
                            values=(medicine_name,qty,name[2],qty*name[2],'Sell')
                            curr.execute(qb, values)
                            conn.commit()
                            amount=qty*data[1]
                            curr.execute("select account from bankings")
                            total=curr.fetchone()[0]
                            curr.execute("update bankings set account=%s",(total+amount,))
                            conn.commit()
                            purchased_items.append((data[0], qty, data[1]))
                            grand_total += amount
                        else:
                            print("SORRY")
                    else:
                        print(f"We have only {data[2]} quantity of {data[0]}\nDo you want it or not if yes press 1 else 0:")
                        consent=int(input())
                        if consent==1:
                            curr.execute("update products set stock_quantity=%s where product_name=%s",(0,medicine_name))
                            conn.commit()
                            qb="insert into transactions(product_name,qty,unit_price,total_price,type) values(%s,%s,%s,%s,%s)"
                            values=(medicine_name,data[2],data[1],data[2]*data[1],'Sell')
                            curr.execute(qb, values)
                            conn.commit()
                            amount=data[1]*data[2]
                            curr.execute("select account from bankings")
                            total=curr.fetchone()[0]
                            curr.execute("update bankings set account=%s",(total+amount,))
                            conn.commit()
                            purchased_items.append((data[0], data[2], data[1]))
                            grand_total += amount
                        else:
                            print("SORRY")
            if  not flag:
                print("SORRY, We don't have this Medicine")

            ch=int(input("Enter 1 if customer wants more medicine else 0:"))
 
        if purchased_items:
            filename = generate_bill(customer_name, purchased_items, grand_total)

    elif a==3:
        ch=1
        while ch:
            medicine_name=input("Enter name of medicine you want to delete from your inventory: ")
            curr.execute("delete from products where product_name=%s",(medicine_name,))
            conn.commit()
            ch=int(input("Do you want more medicines to delete, if yes Press 1 else 0: "))

    elif a==4:
        curr.execute("select * from products")
        data = curr.fetchall()
        formatted_data = [(row[0], row[1], float(row[2]), row[3]) for row in data]
        print(tabulate(formatted_data, headers=["ID", "Medicine", "Price", "Quantity"], tablefmt="grid"))

    elif a==5:
        month=input("Enter the month of which you want to calculate profit/loss: ")
        year=int(input("Enter year:"))
        d={"january":'01',"february":'02',"march":'03',"april":'04',"may":'05',"june":'06',"july":'07',"august":'08',"september":'09',"october":'10',"november":'11',"december":'12'}
        curr.execute("select sum(total_price) from transactions where type=%s and date between %s and %s",("purchase",f"{year}-{d[month]}-01 00:00:00",f"{year}-{str(int(d[month])+1)}-31 00:00:00"))
        data1=curr.fetchone()[0]
        curr.execute("select sum(total_price) from transactions where type=%s and date between %s and %s",("sell",f"{year}-{d[month]}-01 00:00:00",f"{year}-{str(int(d[month])+1)}-31 00:00:00"))
        data2=curr.fetchone()[0]
        if data1==None:
            data1=0
        if data2==None:
            data2=0
        if data2>data1:
            print(f"You have made a profit of {data2-data1}")
        else:
            print(f"You have a loss of {data1-data2}")

    elif a==6:
        break