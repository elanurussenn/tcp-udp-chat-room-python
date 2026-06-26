# TCP/UDP Chat Room Python

Bu proje, Python socket programlama kullanılarak geliştirilmiş TCP ve UDP destekli çoklu istemcili mesaj odası uygulamasıdır. Uygulamada bir server, bir TCP istemcisi ve bir UDP istemcisi bulunmaktadır. Server aynı anda hem TCP hem de UDP istemcilerini dinler ve bağlı kullanıcılar arasında mesaj iletimi sağlar.

## Proje Amacı

Bu projenin amacı, TCP ve UDP taşıma katmanı protokollerinin çalışma mantığını uygulamalı olarak göstermektir. Proje sayesinde bağlantı tabanlı TCP yapısı ile bağlantısız UDP yapısı aynı mesaj odası içerisinde birlikte kullanılmıştır.

Uygulama, farklı protokollerle bağlanan istemcilerin aynı sohbet ortamında haberleşmesini sağlar.

## Kullanılan Teknolojiler

* Python
* Socket Programming
* TCP Socket
* UDP Socket
* Threading
* Client-Server Architecture



## Dosyaların Görevi

### server.py

Server dosyası TCP ve UDP soketlerini başlatır. TCP için `12345`, UDP için `12346` portunu kullanır. TCP istemcileri için ayrı thread oluşturur. UDP mesajları ise ayrı bir UDP listener thread üzerinden dinlenir.

Server, bağlı kullanıcıları ortak bir kullanıcı listesinde tutar ve gelen mesajları gönderen kullanıcı hariç diğer istemcilere iletir.

### client_tcp.py

TCP istemci dosyasıdır. Server’a TCP soketi ile bağlanır. Kullanıcı adını gönderir, mesaj yazılmasını sağlar ve server’dan gelen mesajları ayrı bir thread ile dinler.

### client_udp.py

UDP istemci dosyasıdır. Server’a ilk datagram olarak kullanıcı adını gönderir. Mesajlaşma sırasında server’dan gelen UDP mesajlarını ayrı bir thread ile dinler. Kullanıcı sohbetten ayrılmak istediğinde tam olarak `Gorusuruz` mesajını göndermelidir.

## Özellikler

* TCP ve UDP istemcilerini aynı anda destekler
* Çoklu istemci bağlantısı sağlar
* Her TCP istemcisi için ayrı thread oluşturur
* UDP mesajlarını ayrı listener thread ile dinler
* TCP istemcisinden gelen mesajları UDP istemcilere iletir
* UDP istemcisinden gelen mesajları TCP istemcilere iletir
* Mesajı gönderen kullanıcıya kendi mesajını geri göndermez
* Aynı kullanıcı adının tekrar kullanılmasını engeller
* Kullanıcı adı kontrolünü büyük/küçük harf duyarsız yapar
* Boş mesajların yayınlanmasını engeller
* UDP istemcisi `Gorusuruz` mesajı ile sohbetten ayrılabilir
* TCP istemcisi kapandığında kullanıcı server listesinden silinir

## Çalışma Mantığı

Server başlatıldığında aynı anda iki farklı soket açılır:

* TCP socket: `127.0.0.1:12345`
* UDP socket: `127.0.0.1:12346`

TCP istemcileri server’a bağlantı kurarak dahil olur. UDP istemcileri ise ilk gönderdikleri mesajı kullanıcı adı olarak iletir. Server, her kullanıcı adını ortak kullanıcı listesinde tutar.

Bir istemci mesaj gönderdiğinde server bu mesajı kullanıcı adı ve protokol bilgisiyle birlikte formatlar. Daha sonra mesajı gönderen kullanıcı hariç diğer tüm TCP ve UDP istemcilere gönderir.

Örnek mesaj formatı:

```txt id="w3yk8g"
Ali[TCP] : Selam herkese
```

veya

```txt id="k6vdwq"
Öykü[UDP] : Merhaba Ali
```

## Kullanıcı Adı Kontrolü

Server, kullanıcı adlarını büyük/küçük harf duyarsız şekilde kontrol eder. Örneğin sistemde `Ali` kullanıcı adı varsa, başka bir istemci `ali` kullanıcı adıyla bağlanamaz.

Bu durumda server kullanıcıya şu uyarıyı gönderir:

```txt id="yxp2jy"
Bu kullanıcı zaten sohbet odasında, lütfen başka bir kullanıcı adı giriniz!
```

## UDP Çıkış Mantığı

UDP bağlantısız bir protokol olduğu için istemcinin kapandığı server tarafından doğrudan anlaşılamaz. Bu nedenle UDP istemcisinin sohbetten çıkmak için tam olarak şu mesajı göndermesi gerekir:

```txt id="pc1v01"
Gorusuruz
```

Bu mesaj gönderildiğinde server kullanıcıyı listeden siler ve aynı kullanıcı adıyla tekrar giriş yapılmasına izin verir.

## TCP Çıkış Mantığı

TCP bağlantı tabanlı bir protokol olduğu için istemci kapatıldığında server bağlantının kesildiğini algılar. Bu durumda kullanıcı listeden silinir ve aynı kullanıcı adıyla tekrar giriş yapılabilir.

## Programı Çalıştırma

Önce server dosyası çalıştırılır:

```bash id="n0r4im"
python server.py
```

Daha sonra farklı terminal pencerelerinde TCP istemcileri çalıştırılabilir:

```bash id="s1gp7k"
python client_tcp.py
```

UDP istemcileri için:

```bash id="exsf7x"
python client_udp.py
```

Test için birden fazla terminal açılarak aynı anda birkaç TCP ve UDP istemcisi çalıştırılabilir.

## Test Edilen Senaryolar

Projede aşağıdaki senaryolar test edilmiştir:

* Server’ın TCP ve UDP soketlerini aynı anda dinlemesi
* Üç TCP ve üç UDP istemcisinin eşzamanlı bağlanması
* TCP istemcisinden gönderilen mesajın UDP istemciler tarafından görülmesi
* UDP istemcisinden gönderilen mesajın TCP istemciler tarafından görülmesi
* Aynı kullanıcı adının tekrar kullanılmasının engellenmesi
* Boş mesajların yayınlanmaması
* UDP istemcisinin `Gorusuruz` mesajı ile ayrılması
* UDP istemcisinin çıkıştan sonra aynı kullanıcı adıyla tekrar bağlanabilmesi
* UDP istemcisinin `Gorusuruz` göndermeden kapanması durumunda kullanıcı adının listede kalması
* TCP istemcisi kapatıldığında kullanıcının listeden silinmesi
* TCP istemcisinin aynı kullanıcı adıyla tekrar bağlanabilmesi

## Sonuç

Bu proje, TCP ve UDP protokollerinin temel farklarını uygulamalı olarak göstermektedir. TCP istemcileri bağlantı tabanlı çalışırken, UDP istemcileri bağlantısız şekilde mesaj gönderir. Server iki protokolü aynı anda dinleyerek farklı istemci türlerini ortak bir mesaj odasında buluşturur.

Bu yönüyle proje, bilgisayar ağları, socket programlama ve çoklu istemci yönetimi konularını öğrenmek için uygun bir örnek uygulamadır.

## Lisans

Bu proje eğitim amacıyla hazırlanmıştır.
