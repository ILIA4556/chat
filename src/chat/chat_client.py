import logging
import socket
import tkinter as tk
import threading
from threading import Thread

logging.basicConfig(filename="client.log",level=logging.INFO,format="%(asctime)s [%(levelname)s]: %(message)s")
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_host = "192.168.31.122"
server_port = 12345
server_adress = (server_host,server_port)

# root = tk.Tk()
# root.title("СУПер ЧАТ!")

# frame = tk.Frame(root)
# frame.pack(padx=10, pady=10)

# chat_text = tk.Text(frame, state=tk.DISABLED,wrap=tk.WORD)
# chat_text.grid(row=0, column=0,padx=10,pady=10)

# scrollbar = tk.Scrollbar(frame, state=tk.DISABLED,wrap=tk.WORD)
# chat_text.grid(row=0, column=1, sticky=tk.NS)
# scrollbar = tk.Scrollbar(frame, orient=tk.VERTICAL, command=chat_text.yview)
# chat_text.config(yscrollcommand=scrollbar.set)
# scrollbar.grid(row=0, column=1, sticky=tk.NS)

# entry = tk.Entry(frame, width=50)
# entry.grid(row=1, column=0)

def send_message(message):

    # message = entry.get()
    if not message:
        return
    try:
        client_socket.send(message.encode('utf-8'))
        logging.info(f"sent:{message}")
        # entry.delete(0,tk.END)
    except Exception as e:
        logging.error(f"Error while trying to send message: {str(e)}")

def close_client():
    try:
        client_socket.close
        # root.destroy()
        logging.info("Disconected")
    except:
        pass

def recieve_message():
    while True:
        try:
            message = client_socket.recv(2048).decode('utf-8')
            logging.info(f"recived: {message}")
            print(message)
            # chat_text.config(state=tk.NORMAL)
            # chat_text.insert(tk.END, message + "\n")
        except Exception as e:
            logging.error(f"Error while recieving message: {str(e)}")
            break
    client_socket.close()

#try:
client_socket.connect(server_adress)
logging.info("Connected")
# except Exception as e:
# logging.error(f"Coudn't connect to server: {e}")

recieving_thread = Thread(target=recieve_message)
recieving_thread.daemon = True
recieving_thread.start()

while True:
    message = input(">>> ")
    send_message(message)
    


# send_button = tk.Button(frame, text="Отправить", command=send_message)
# send_button.grid(row=2, column=0, pady=10)

# root.protocol("WM_DELETE_WINDOW", close_client)

# root.mainloop()
