import socket
import threading

HOST = "127.0.0.1"
TCP_PORT = 12345


def receive_messages(reader):
    try:
        while True:
            message = reader.readline()

            if not message:
                print("Server bağlantısı kapandı.")
                break

            print(message.strip())

    except:
        print("Server ile bağlantı kesildi.")


def main():
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        client_socket.connect((HOST, TCP_PORT))
    except:
        print("Server'a bağlanılamadı. Önce server dosyasını çalıştırmalısınız.")
        return

    reader = client_socket.makefile("r", encoding="utf-8")

    while True:
        server_message = reader.readline()

        if not server_message:
            print("Server bağlantısı kapandı.")
            client_socket.close()
            return

        print(server_message.strip())

        username = input("> ")
        client_socket.sendall((username + "\n").encode("utf-8"))

        response = reader.readline()

        if not response:
            print("Server bağlantısı kapandı.")
            client_socket.close()
            return

        response = response.strip()
        print(response)

        if response.startswith("Hoşgeldiniz"):
            break

    receiver_thread = threading.Thread(
        target=receive_messages,
        args=(reader,)
    )
    receiver_thread.daemon = True
    receiver_thread.start()

    print("Mesaj yazabilirsiniz. TCP istemcisinden çıkmak için pencereyi kapatabilir veya CTRL + C yapabilirsiniz.")

    try:
        while True:
            message = input()
            client_socket.sendall((message + "\n").encode("utf-8"))

    except KeyboardInterrupt:
        print("\nTCP istemcisi kapatılıyor...")

    except:
        print("Mesaj gönderilirken hata oluştu.")

    finally:
        try:
            client_socket.close()
        except:
            pass


if __name__ == "__main__":
    main()