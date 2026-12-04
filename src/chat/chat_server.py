import logging
import socket
import threading
from threading import Thread
import time

prefix = "/"
commands_list = {"help"}
logging.basicConfig(filename="server.log",level=logging.INFO,format="%(asctime)s [%(levelname)s]: %(message)s")
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
host = "192.168.31.122"
port = 12345
server_socket.bind((host, port))
server_socket.listen()
client_connections = []
client_usernames = {}
def handle_client(client):
    try:
        client.send("Введите свое имя: ".encode("utf-8"))
        username = client.recv(2048).decode("utf-8")
        while username in client_usernames.values() or username.lower() == "server" or username.lower() == "admin" or username.lower() == "moderator":
            client.send("Имя пользователя уже занято!".encode('utf-8'))
            username = client.recv(2048).decode("utf-8")
        client_usernames[client] = username
        client_connections.append(client)
        broadcast("Server",f"{username} connected")
        logging.info(f"{username} connected")
        print(f"{username} connected")
        client.send("Welcome!".encode("utf-8"))
        while True:
            message = client.recv(2048).decode("utf-8")
            broadcast(client_usernames[client],message=message)
            logging.info(f"Recieved message: {message}")
            print(username,":",message)
    except:
        remove(client)

def remove(client):
    if client in client_connections:
        client_connections.remove(client)
        username = client_usernames[client]
        del client_usernames[client]
        client.close()
        broadcast("Server",f"{username} disconected")
        logging.info(f"{username} disconected")
        print((f"{username} disconected"))

def broadcast(username,message):
    for client in client_connections:
        try:
            if not client_usernames[client] == username:
                client.send("<".encode("UTF-8") + username.encode("UTF-8") + ">".encode("UTF-8") +" :".encode("UTF-8") + message.encode("UTF-8"))
                logging.info(f"broadcasted to {client}")
        except:
            remove(client)

while True:
    client,adress = server_socket.accept()
    logging.info(f"Connected to {adress}")
    client_thread = Thread(target=handle_client,args=(client,))
    client_thread.start()




