import socket
import threading
import time

HOST = "127.0.0.1"
TCP_PORT = 12345
UDP_PORT = 12346
BUFFER_SIZE = 1024

users = {}
users_lock = threading.Lock()

udp_socket = None
udp_send_lock = threading.Lock()


def send_tcp(conn, message, lock=None):
    try:
        if lock is None:
            conn.sendall((message + "\n").encode("utf-8"))
        else:
            with lock:
                conn.sendall((message + "\n").encode("utf-8"))
    except:
        pass


def send_udp(address, message):
    global udp_socket

    try:
        with udp_send_lock:
            udp_socket.sendto(message.encode("utf-8"), address)
    except:
        pass


def add_user(username, protocol, conn=None, address=None, send_lock=None):
    username_key = username.casefold()

    with users_lock:
        if username_key in users:
            return False

        users[username_key] = {
            "username": username,
            "protocol": protocol,
            "conn": conn,
            "address": address,
            "send_lock": send_lock
        }

    return True


def remove_user(username):
    username_key = username.casefold()
    removed_user = None

    with users_lock:
        if username_key in users:
            removed_user = users.pop(username_key)

    if removed_user is None:
        return

    protocol = removed_user["protocol"]

    leave_message = f"{username} - [{protocol}] sohbet odasından ayrıldı"
    print(leave_message)

    broadcast(leave_message, excluded_username=username)

    if protocol == "TCP":
        try:
            removed_user["conn"].close()
        except:
            pass


def broadcast(message, excluded_username=None):
    tcp_clients = []
    udp_clients = []

    with users_lock:
        for user_key, user_info in users.items():
            current_username = user_info["username"]

            if excluded_username is not None:
                if current_username.casefold() == excluded_username.casefold():
                    continue

            if user_info["protocol"] == "TCP":
                tcp_clients.append((user_info["conn"], user_info["send_lock"]))

            elif user_info["protocol"] == "UDP":
                udp_clients.append(user_info["address"])

    for conn, lock in tcp_clients:
        send_tcp(conn, message, lock)

    for address in udp_clients:
        send_udp(address, message)


def handle_tcp_client(conn, address):
    username = None
    client_send_lock = threading.Lock()

    try:
        reader = conn.makefile("r", encoding="utf-8")

        while True:
            send_tcp(conn, "Kullanıcı adınızı giriniz:", client_send_lock)

            received_username = reader.readline()

            if not received_username:
                return

            received_username = received_username.strip()

            if received_username == "":
                send_tcp(conn, "Kullanıcı adı boş olamaz!", client_send_lock)
                continue

            if add_user(received_username, "TCP", conn=conn, send_lock=client_send_lock):
                username = received_username
                break
            else:
                send_tcp(conn, "Bu kullanıcı zaten sohbet odasında, lütfen başka bir kullanıcı adı giriniz!", client_send_lock)

        join_message = f"{username} - [TCP] ile sohbet odasına katıldı."
        welcome_message = f"Hoşgeldiniz {username}, [TCP] ile bağlısınız!"

        print(join_message)
        send_tcp(conn, welcome_message, client_send_lock)
        broadcast(join_message, excluded_username=username)

        while True:
            message = reader.readline()

            if not message:
                break

            message = message.strip()

            if message == "":
                continue

            formatted_message = f"{username}[TCP] : {message}"

            print(formatted_message)
            broadcast(formatted_message, excluded_username=username)

    except:
        pass

    finally:
        if username is not None:
            remove_user(username)
        else:
            try:
                conn.close()
            except:
                pass


def tcp_listener():
    tcp_server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    tcp_server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    tcp_server_socket.bind((HOST, TCP_PORT))
    tcp_server_socket.listen()

    print(f"TCP sunucusu başlatıldı: {HOST}:{TCP_PORT}")

    while True:
        conn, address = tcp_server_socket.accept()

        client_thread = threading.Thread(
            target=handle_tcp_client,
            args=(conn, address)
        )

        client_thread.daemon = True
        client_thread.start()


def udp_listener():
    global udp_socket

    udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_socket.bind((HOST, UDP_PORT))

    udp_address_to_username = {}

    print(f"UDP sunucusu başlatıldı: {HOST}:{UDP_PORT}")

    while True:
        try:
            data, address = udp_socket.recvfrom(BUFFER_SIZE)

            raw_message = data.decode("utf-8")
            message = raw_message.strip()

            if address not in udp_address_to_username:
                if message == "":
                    send_udp(address, "Kullanıcı adı boş olamaz!")
                    continue

                username = message

                if add_user(username, "UDP", address=address):
                    udp_address_to_username[address] = username

                    join_message = f"{username} - [UDP] ile sohbet odasına katıldı."
                    welcome_message = f"Hoşgeldiniz {username}, [UDP] ile bağlısınız!"

                    print(join_message)
                    send_udp(address, welcome_message)
                    broadcast(join_message, excluded_username=username)

                else:
                    send_udp(address, "Bu kullanıcı zaten sohbet odasında, lütfen başka bir kullanıcı adı giriniz!")

                continue

            username = udp_address_to_username[address]

            if raw_message == "Gorusuruz":
                send_udp(address, "Sohbet odasından ayrıldınız.")
                udp_address_to_username.pop(address, None)
                remove_user(username)
                continue

            if message == "":
                continue

            formatted_message = f"{username}[UDP] : {message}"

            print(formatted_message)
            broadcast(formatted_message, excluded_username=username)

        except:
            pass


def main():
    print("Server başlatılıyor...")

    tcp_thread = threading.Thread(target=tcp_listener)
    udp_thread = threading.Thread(target=udp_listener)

    tcp_thread.daemon = True
    udp_thread.daemon = True

    tcp_thread.start()
    udp_thread.start()

    print("Server aktif. TCP ve UDP istemciler bekleniyor...")

    while True:
        time.sleep(1)


if __name__ == "__main__":
    main()