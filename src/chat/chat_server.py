import logging
import socket
import threading
from threading import Thread
import time
from colorama import Fore


prefix = "/"
commands_list = {"help"}
logging.basicConfig(filename="server.log",level=logging.INFO,format="%(asctime)s [%(levelname)s]: %(message)s")
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
host = input("Enter host ip:")
port = 12345
server_socket.bind((host, port))
server_socket.listen()
client_connections = []
client_permisions = {}
client_usernames = {}
PERMISION_USER = 0
PERMISION_MOD = 1
PERMISION_OP = 2

def permission_requiered(level):
    def outer_wrapper(func):
        def wrapper(requestor, *args, **kwargs):
            if level <= client_permisions[requestor]:
                return func(requestor,*args, **kwargs)
            return Fore.RED+f"Permission denied required level {requestor}"+Fore.RESET
        return wrapper
    return outer_wrapper

def handle_client(client):
    try:
        client.send("Введите свое имя: ".encode("utf-8"))
        username = client.recv(2048).decode("utf-8")
        while username in client_usernames.values() or username.lower() == "server" or username.lower() == "admin" or username.lower() == "moderator":
            client.send("Имя пользователя уже занято!".encode('utf-8'))
            username = client.recv(2048).decode("utf-8")
        client_usernames[client] = username
        client_permisions[client] = PERMISION_USER
        client_connections.append(client)
        broadcast("Server",f"{username} connected")
        logging.info(f"{username} connected")
        print(f"{username} connected")
        client.send("Welcome!".encode("utf-8"))
        # if username == "1":
        #     client_permisions[client] = PERMISION_OP
        while True:
            message = client.recv(2048).decode("utf-8")
            parse_command(client,message)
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
                client.send("<".encode("UTF-8") + username.encode("UTF-8") + ">".encode("UTF-8") +":".encode("UTF-8") + message.encode("UTF-8"))
        except:
            remove(client)

@permission_requiered(PERMISION_OP)
def change_permission(requestor,client,level):
    if client_permisions[requestor] >= level:
        client_permisions[client] = level
        logging.info(f"{client_usernames[client]} got permission {level}")
        print(Fore.YELLOW+f"{client_usernames[client]} got permission {level}"+Fore.RESET)
        return f"{client_usernames[client]} got permission {level}"
    else:
        return f"Your permision level is {client_permisions[requestor]} and is lower than {level}"

@permission_requiered(PERMISION_MOD)
def ban(requestor,client):
    client.send("You are banned!".encode("UTF-8"))
    remove(client)

@permission_requiered(PERMISION_USER)
def me(requestor,message):
    for client in client_connections:
        try:
            if not client == requestor:
                client.send(f"{client_usernames[requestor]} ".encode("UTF-8") + message.encode("UTF-8"))
                logging.info(f"{client_usernames[requestor]} "+message)
        except:
            remove(client)


def parse_command(requestor,message:str):
    if message.startswith("/"):
        message = message.removeprefix("/")
        match message.split():
            case ["ban",user]:
                for client,username in client_usernames.items():
                    if username == user:
                        ban(requestor,client)
                        return f"{client} is banned"
            case ["permission",user,level]:
                for client,username in client_usernames.items():
                    if username == user:
                        try:
                            level = int(level)
                        except:
                            requestor.send("level is int, not str!")
                        # change_permission(requestor,client,level)
                        requestor.send(change_permission(requestor,client,level).encode("UTF-8"))
                        return
            
            case _:
                requestor.send("Unknown command".encode("UTF-8"))
    else:
        broadcast(client_usernames[requestor],message=message)
        logging.info(f"<{client_usernames[requestor]}>:{message}")
        print(client_usernames[requestor],":",message)

while True:
    client,adress = server_socket.accept()
    logging.info(f"Connected to {adress}")
    client_thread = Thread(target=handle_client,args=(client,))
    client_thread.start()




