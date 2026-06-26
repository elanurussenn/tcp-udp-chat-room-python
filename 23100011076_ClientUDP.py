import socket
import threading

HOST = "127.0.0.1"
UDP_PORT = 12346
BUFFER_SIZE = 1024

running = True


def receive_messages(client_socket):
    global running

    while running:
        try:
            data, address = client_socket.recvfrom(BUFFER_SIZE)
            message = data.decode("utf-8").strip()

            if message != "":
                print(message)

        except socket.timeout:
            continue

        except:
            break


def main():
    global running

    client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    client_socket.settimeout(1)

    server_address = (HOST, UDP_PORT)

    while True:
        username = input("Kullanıcı adınızı giriniz: ")
        client_socket.sendto(username.encode("utf-8"), server_address)

        try:
            data, address = client_socket.recvfrom(BUFFER_SIZE)
            response = data.decode("utf-8").strip()

            print(response)

            if response.startswith("Hoşgeldiniz"):
                break

        except socket.timeout:
            print("Server yanıt vermedi. Tekrar deneyiniz.")

    receiver_thread = threading.Thread(
        target=receive_messages,
        args=(client_socket,)
    )
    receiver_thread.daemon = True
    receiver_thread.start()

    print("Mesaj yazabilirsiniz.")
    print("UDP istemcisinden çıkmak için tam olarak şu mesajı yazınız: Gorusuruz")

    try:
        while True:
            message = input()
            client_socket.sendto(message.encode("utf-8"), server_address)

            if message == "Gorusuruz":
                running = False
                break

    except KeyboardInterrupt:
        print("\nUDP istemcisi kapatılıyor...")

    except:
        print("Mesaj gönderilirken hata oluştu.")

    finally:
        running = False

        try:
            client_socket.close()
        except:
            pass


if __name__ == "__main__":
    main()