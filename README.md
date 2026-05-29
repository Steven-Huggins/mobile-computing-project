# Mobile Computing Project

A client-server chat application for a mobile computing course project. The project includes a Qt/C++ graphical chat client, Android build configuration generated for Qt, and a Python TCP server that handles registration, login, chat creation, message delivery, and chat history storage.

## Features

* User registration and login
* Dynamic-key validation for login and registration requests
* Private chat and group chat support
* Real-time message delivery over TCP sockets
* Chat history retrieval
* Optional client-side message encryption using XOR and Base64 encoding
* Connection metadata display, including IP address and connection count
* Python test client and automated chat-system test script
* Qt Android project files for mobile deployment

## Project Structure

```text
.
├── CMakeLists.txt              # Qt/C++ build configuration
├── README.md                   # Project documentation
├── android/                    # Qt Android build files
├── src/
│   ├── main.cpp                # Qt application entry point
│   ├── mainwindow.h            # Main window declarations
│   ├── mainwindow.cpp          # Login and chat UI logic
│   ├── chatclient.h            # Chat client and network worker declarations
│   └── chatclient.cpp          # TCP client, JSON protocol, and response handling
├── server.py                   # Python TCP server
├── client.py                   # Python command-line test client
├── database.py                 # File-based user, group, and message storage
├── message_handler.py          # Chat group and message handling logic
└── test.py                     # Automated test script for registration, login, and chat flows
```

## Technology Stack

### Client

* C++17
* Qt 5 or Qt 6
* Qt Widgets
* Qt Network
* CMake 3.16 or newer

### Server

* Python 3
* TCP sockets
* JSON message format
* Thread-based client handling
* File-based persistence

## System Overview

The system uses a client-server architecture.

The Qt client provides the graphical interface for users to register, log in, create chats, send messages, and view chat history. The client communicates with the server through a TCP socket.

The Python server listens for incoming TCP connections, validates user requests, manages logged-in clients, creates chat groups, forwards messages to online users, and stores chat history in local text files.

Messages are sent using a simple length-prefixed protocol:

1. The sender serializes a JSON object.
2. A 4-byte big-endian message length is added before the JSON payload.
3. The receiver reads the length first, then reads the full JSON message.

## Main Functions

### Registration and Login

Users can create an account and log in with a username and password. Login and registration requests include a dynamic key generated from a shared secret and the current time window.

### Chat Creation

Users can create chats by entering one or more usernames. A two-user chat works as a private chat, while a chat with more users works as a group chat.

If the same group already exists, the server returns the existing group ID instead of creating a duplicate group.

### Message Sending

After joining or creating a chat, users can send messages to the current group. The server stores each message and forwards it to online users in the group.

### Chat History

Users can request the message history of a group. The server returns saved messages if the requesting user belongs to that group.

### Optional Message Encryption

The Qt client supports optional message encryption. When an encryption key is provided, outgoing messages are encrypted with XOR and encoded with Base64. When a decryption key is provided, received messages are decoded and decrypted before display.

This feature is intended for demonstration purposes only and should not be used as production-grade encryption.

## Getting Started

### Prerequisites

Install the following tools before running the project:

* Python 3.8 or newer
* CMake 3.16 or newer
* Qt 5 or Qt 6 with the Widgets and Network modules
* A C++ compiler supported by Qt
* Qt Creator, recommended for building and deploying the Android version

## Running the Python Server

Start the server first:

```bash
python server.py
```

By default, the server listens on:

```text
localhost:5904
```

The server creates local storage files automatically, including files for users, groups, IP statistics, connections, and group chat histories.

## Running the Python Test Client

After starting the server, run:

```bash
python client.py
```

This script demonstrates registration, login, chat creation, message sending, and history retrieval.

## Running the Automated Test

Start the server first, then run:

```bash
python test.py
```

The test script creates multiple clients, registers users, logs them in, creates private and group chats, sends messages, retrieves chat history, and tests duplicate group creation.

## Building the Qt Desktop Client

From the project root, run:

```bash
cmake -S . -B build
cmake --build build
```

Then run the generated executable:

```bash
./build/QtChatClient
```

On Windows, the executable may be located in a configuration-specific folder such as:

```text
build/Debug/QtChatClient.exe
```

or:

```text
build/Release/QtChatClient.exe
```

## Running the Qt Client with a Local Server

The Qt client currently connects to a hard-coded server address in `src/chatclient.cpp`.

To run the client with a local server, update the connection target from the remote IP address to:

```cpp
socket->connectToHost("localhost", 5904);
```

or replace `localhost` with the IP address of the machine running `server.py`.

After changing the server address, rebuild the Qt client.

## Android Build Notes

The repository includes Android build files under the `android/` directory. These files are intended to be used with Qt's Android deployment workflow.

For Android deployment, open the project in Qt Creator, configure an Android kit, and build/deploy through Qt Creator. The Android Gradle files depend on variables generated by Qt Creator and Qt deployment tools, so manually editing them may break the build.

## Usage Guide

1. Start the Python server.
2. Launch the Qt client.
3. Register a new user.
4. Log in with the registered username and password.
5. Enter one or more usernames to create a chat.
6. Optionally enter encryption and decryption keys.
7. Type a message and click **send**.
8. View incoming messages and chat history in the chat window.

## Data Storage

The server uses simple local files for persistence:

* `users.txt` stores registered users.
* `groups.txt` stores chat group membership.
* `group<id>.txt` stores chat messages for each group.
* `connections.txt` stores connection history.
* `ip_stats.txt` stores IP connection statistics.
* `current_group_id.txt` stores the latest generated group ID.
* `server_connections.log` stores server connection logs.

These files are generated automatically when the server runs.

## Security Notes

This project is designed as a course project and demonstration system.

Current limitations include:

* Passwords are stored in plain text.
* The shared secret key is hard-coded.
* The optional XOR/Base64 message encryption is not secure for production use.
* The Qt client uses a hard-coded server address.
* The file-based database is not suitable for large-scale or concurrent production use.

For a production system, consider adding password hashing, TLS, proper authentication tokens, database-backed storage, secure key management, and stronger encryption.

## Testing

The recommended manual test flow is:

```bash
python server.py
```

In another terminal:

```bash
python test.py
```

Expected behavior:

* Multiple users are registered.
* Users log in successfully.
* A private chat is created.
* A group chat is created.
* Messages are exchanged.
* Chat history is retrieved.
* Duplicate group creation returns the existing group.

## License

No license file is currently included in this repository. Add a license before distributing or publishing this project for reuse.

## Author

Steven Huggins
