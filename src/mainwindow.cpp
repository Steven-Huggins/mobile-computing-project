#include "mainwindow.h"
#include <QMessageBox>
#include <QDateTime>
#include <QJsonObject>
#include <QJsonArray>
#include <QLabel>

MainWindow::MainWindow(QWidget *parent)
    : QMainWindow(parent)
{
    client = new ChatClient(this);
    setupUI();
    setupConnections();
}

MainWindow::~MainWindow() {}

void MainWindow::setupUI() {

    loginWidget = new QWidget(this);
    QVBoxLayout *loginLayout = new QVBoxLayout(loginWidget);

    usernameInput = new QLineEdit(loginWidget);
    passwordInput = new QLineEdit(loginWidget);
    loginButton = new QPushButton("login", loginWidget);
    registerButton = new QPushButton("register", loginWidget);

    usernameInput->setPlaceholderText("username");
    passwordInput->setPlaceholderText("password");
    passwordInput->setEchoMode(QLineEdit::Password);

    loginLayout->addWidget(usernameInput);
    loginLayout->addWidget(passwordInput);
    loginLayout->addWidget(loginButton);
    loginLayout->addWidget(registerButton);


    chatWidget = new QWidget(this);
    QVBoxLayout *chatLayout = new QVBoxLayout(chatWidget);

    QHBoxLayout *groupCreateLayout = new QHBoxLayout();
    userInputLine = new QLineEdit(chatWidget);
    createGroupChatButton = new QPushButton("create group chat", chatWidget);
    userInputLine->setPlaceholderText("input username");
    groupCreateLayout->addWidget(userInputLine);
    groupCreateLayout->addWidget(createGroupChatButton);


    QHBoxLayout *keyLayout = new QHBoxLayout();
    encryptKeyInput = new QLineEdit(chatWidget);
    decryptKeyInput = new QLineEdit(chatWidget);
    encryptKeyInput->setPlaceholderText("encrypt");
    decryptKeyInput->setPlaceholderText("decrpyt");
    keyLayout->addWidget(new QLabel("enkey:", chatWidget));
    keyLayout->addWidget(encryptKeyInput);
    keyLayout->addWidget(new QLabel("dekey:", chatWidget));
    keyLayout->addWidget(decryptKeyInput);

    // 聊天显示区域
    chatDisplay = new QTextEdit(chatWidget);
    chatDisplay->setReadOnly(true);


    QHBoxLayout *messageLayout = new QHBoxLayout();
    messageInput = new QLineEdit(chatWidget);
    sendButton = new QPushButton("send", chatWidget);
    messageLayout->addWidget(messageInput);
    messageLayout->addWidget(sendButton);

    chatLayout->addLayout(groupCreateLayout);
    chatLayout->addLayout(keyLayout);
    chatLayout->addWidget(chatDisplay);
    chatLayout->addLayout(messageLayout);


    setCentralWidget(loginWidget);
    chatWidget->hide();
}

void MainWindow::setupConnections() {
    connect(loginButton, &QPushButton::clicked, this, &MainWindow::onLogin);
    connect(registerButton, &QPushButton::clicked, this, &MainWindow::onRegister);
    connect(createGroupChatButton, &QPushButton::clicked, this, &MainWindow::onCreateGroupChat);
    connect(sendButton, &QPushButton::clicked, this, &MainWindow::onSendMessage);
    connect(messageInput, &QLineEdit::returnPressed, this, &MainWindow::onSendMessage);

    connect(client, &ChatClient::messageReceived, this, &MainWindow::onMessageReceived);
    connect(client, &ChatClient::loginSuccess, this, &MainWindow::onLoginSuccess);
    connect(client, &ChatClient::registerSuccess, this, &MainWindow::onRegisterSuccess);
    connect(client, &ChatClient::registerError, this, &MainWindow::onRegisterError);
    connect(client, &ChatClient::historyReceived, this, &MainWindow::onHistoryReceived);
    connect(client, &ChatClient::chatCreated, this, &MainWindow::handleNewChat);


    connect(encryptKeyInput, &QLineEdit::textChanged, this, &MainWindow::updateEncryptKey);
    connect(decryptKeyInput, &QLineEdit::textChanged, this, &MainWindow::updateDecryptKey);
}

void MainWindow::updateEncryptKey() {
    encryptKey = encryptKeyInput->text().trimmed();
}

void MainWindow::updateDecryptKey() {
    decryptKey = decryptKeyInput->text().trimmed();
}

QString MainWindow::encryptMessage(const QString &message) {
    if (encryptKey.isEmpty()) {
        return message;
    }

    //UTF-8
    QByteArray messageBytes = message.toUtf8();
    QByteArray keyBytes = encryptKey.toUtf8();
    QByteArray encryptedBytes;

    //xor
    for(int i = 0; i < messageBytes.size(); i++) {
        encryptedBytes.append(messageBytes[i] ^ keyBytes[i % keyBytes.size()]);
    }

    //Base64
    return QString::fromLatin1(encryptedBytes.toBase64());
}

QString MainWindow::decryptMessage(const QString &message) {
    if (decryptKey.isEmpty()) {
        return message;
    }

    //Base64
    QByteArray encryptedBytes = QByteArray::fromBase64(message.toLatin1());
    QByteArray keyBytes = decryptKey.toUtf8();
    QByteArray decryptedBytes;

    //xor
    for(int i = 0; i < encryptedBytes.size(); i++) {
        decryptedBytes.append(encryptedBytes[i] ^ keyBytes[i % keyBytes.size()]);
    }

    //QString
    return QString::fromUtf8(decryptedBytes);
}

void MainWindow::onLogin() {
    QString username = usernameInput->text();
    QString password = passwordInput->text();

    if (username.isEmpty() || password.isEmpty()) {
        QMessageBox::warning(this, "error", "can't be null");
        return;
    }

    currentUsername = username;
    client->login(username, password);
}

void MainWindow::onRegister() {
    QString username = usernameInput->text();
    QString password = passwordInput->text();

    if (username.isEmpty() || password.isEmpty()) {
        QMessageBox::warning(this, "error", "can't be null");
        return;
    }

    client->registerUser(username, password);
}

void MainWindow::onCreateGroupChat() {
    QString users = userInputLine->text();
    QStringList userList = users.split(",", Qt::SkipEmptyParts);

    if (!userList.contains(currentUsername)) {
        userList.append(currentUsername);
    }

    client->createChat(userList);
}

void MainWindow::onSendMessage() {
    if (currentGroupId.isEmpty()) {
        QMessageBox::warning(this, "error", "join chat first");
        return;
    }

    QString message = messageInput->text().trimmed();
    if (!message.isEmpty()) {
        // encry
        QString processedMessage = encryptMessage(message);
        client->sendMessage(currentGroupId, processedMessage);
        messageInput->clear();
    }
}

void MainWindow::handleNewChat(const QString &groupId) {
    currentGroupId = groupId;
    chatDisplay->clear();
    QString timestamp = QDateTime::currentDateTime().toString("yyyy-MM-dd hh:mm:ss");
    chatDisplay->append(QString("[%1] sys: chat create success，groupID：%2").arg(timestamp).arg(groupId));

    userInputLine->clear();
    setWindowTitle(QString("group - %1").arg(groupId));
}

void MainWindow::onMessageReceived(const QString &sender, const QString &message) {
    QString timestamp = QDateTime::currentDateTime().toString("yyyy-MM-dd hh:mm:ss");

    // decriypt
    QString displayMessage = decryptMessage(message);

    chatDisplay->append(QString("[%1] %2: %3")
                            .arg(timestamp)
                            .arg(sender)
                            .arg(displayMessage));
}

void MainWindow::onLoginSuccess(const QString &message) {
    QMessageBox::information(this, "login success", message);
    switchToChat();
}

void MainWindow::onRegisterSuccess(const QString &message) {
    QMessageBox::information(this, "register success", message);
}

void MainWindow::onRegisterError(const QString &message) {
    QMessageBox::warning(this, "login error", message);
}

void MainWindow::onHistoryReceived(const QJsonArray &messages) {
    chatDisplay->clear();
    for (const QJsonValue &value : messages) {
        QJsonObject msg = value.toObject();
        QString sender = msg["sender"].toString();
        QString content = msg["message"].toString();

        //dec
        content = decryptMessage(content);

        QString timestamp = QDateTime::fromMSecsSinceEpoch(
                                msg["timestamp"].toDouble() * 1000).toString("yyyy-MM-dd hh:mm:ss");
        QString ip = msg["ip"].toString();
        int count = msg["connection_count"].toInt();

        chatDisplay->append(QString("[%1] ip: %2 connection_count: %3 %4: %5")
                                .arg(timestamp)
                                .arg(ip)
                                .arg(count)
                                .arg(sender)
                                .arg(content));
    }
}

void MainWindow::switchToChat() {
    loginWidget->hide();
    setCentralWidget(chatWidget);
    chatWidget->show();
}
