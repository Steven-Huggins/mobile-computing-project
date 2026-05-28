#include "chatclient.h"

NetworkWorker::NetworkWorker(QObject *parent) : QObject(parent) {
    socket = new QTcpSocket(this);

    connect(socket, &QTcpSocket::connected, this, &NetworkWorker::onConnected);
    connect(socket, &QTcpSocket::disconnected, this, &NetworkWorker::onDisconnected);
    connect(socket, &QTcpSocket::readyRead, this, &NetworkWorker::onReadyRead);
    connect(socket, &QTcpSocket::errorOccurred, this, &NetworkWorker::handleError);
}

NetworkWorker::~NetworkWorker() {
    if (socket->state() == QAbstractSocket::ConnectedState) {
        socket->disconnectFromHost();
    }
    delete socket;
}

void NetworkWorker::connectToServer() {
    if (socket->state() == QAbstractSocket::ConnectedState) {
        qDebug() << "Already connected to server";
        return;
    }

    if (socket->state() != QAbstractSocket::UnconnectedState) {
        socket->abort();
    }

    qDebug() << "Connecting to server...";
    socket->connectToHost("47.109.73.150", 5904);
}

void NetworkWorker::disconnectFromServer() {
    if (socket->state() == QAbstractSocket::ConnectedState) {
        socket->disconnectFromHost();
    }
}

void NetworkWorker::sendData(const QByteArray &data) {
    if (socket && socket->state() == QAbstractSocket::ConnectedState) {
        socket->write(data);
        socket->flush();
    }
}

void NetworkWorker::onConnected() {
    emit connected();
}

void NetworkWorker::onDisconnected() {
    emit disconnected();
}

void NetworkWorker::onReadyRead() {
    while (socket->bytesAvailable() > 0) {
        if (expectedMessageLength == 0) {
            if (socket->bytesAvailable() < 4) {
                return;
            }
            QByteArray lengthBytes = socket->read(4);
            QDataStream stream(lengthBytes);
            stream.setByteOrder(QDataStream::BigEndian);
            stream >> expectedMessageLength;
        }

        if (socket->bytesAvailable() >= expectedMessageLength) {
            QByteArray messageData = socket->read(expectedMessageLength);
            emit dataReceived(messageData);
            expectedMessageLength = 0;
        } else {
            return;
        }
    }
}

void NetworkWorker::handleError(QAbstractSocket::SocketError socketError) {
    emit error(socket->errorString());
}

ChatClient::ChatClient(QObject *parent) : QObject(parent) {
    workerThread = new QThread(this);
    worker = new NetworkWorker();
    worker->moveToThread(workerThread);

    connect(workerThread, &QThread::finished, worker, &QObject::deleteLater);
    connect(this, &ChatClient::connectToServerSignal, worker, &NetworkWorker::connectToServer);
    connect(this, &ChatClient::sendDataSignal, worker, &NetworkWorker::sendData);
    connect(worker, &NetworkWorker::dataReceived, this, &ChatClient::handleNetworkData);
    connect(worker, &NetworkWorker::error, this, &ChatClient::handleNetworkError);

    secretKey = "123";
    currentGroupId = "";

    workerThread->start();
    emit connectToServerSignal();
}

ChatClient::~ChatClient() {
    workerThread->quit();
    workerThread->wait();
}

QString ChatClient::generateDynamicKey() {
    QMutexLocker locker(&mutex);
    qint64 currentTime = QDateTime::currentSecsSinceEpoch();
    QString time1 = QString::number((currentTime / 10) * 10 - 10);
    QString time2 = QString::number((currentTime / 10) * 10);

    QCryptographicHash hash1(QCryptographicHash::Sha256);
    QString input1 = secretKey + time1;
    hash1.addData(input1.toUtf8());
    QString hash1Str = QString(hash1.result().toHex());

    QCryptographicHash hash2(QCryptographicHash::Sha256);
    QString input2 = secretKey + time2;
    hash2.addData(input2.toUtf8());
    QString hash2Str = QString(hash2.result().toHex());

    return hash1Str + hash2Str;
}

void ChatClient::login(const QString &username, const QString &password) {
    this->username = username;

    QJsonObject information;
    information["username"] = username;
    information["password"] = password;
    information["dynamic_key"] = generateDynamicKey();

    QJsonObject request;
    request["action"] = "login";
    request["information"] = information;

    sendRequest(request);
}

void ChatClient::registerUser(const QString &username, const QString &password) {
    QJsonObject information;
    information["username"] = username;
    information["password"] = password;
    information["dynamic_key"] = generateDynamicKey();

    QJsonObject request;
    request["action"] = "register";
    request["information"] = information;

    sendRequest(request);
}

void ChatClient::createChat(const QStringList &users) {
    QJsonObject information;
    information["users"] = QJsonArray::fromStringList(users);

    QJsonObject request;
    request["action"] = "create_chat";
    request["information"] = information;

    sendRequest(request);
}

void ChatClient::sendMessage(const QString &groupId, const QString &message) {
    QJsonObject information;
    information["sender"] = username;
    information["group_id"] = groupId;
    information["message"] = message;

    QJsonObject request;
    request["action"] = "send_message";
    request["information"] = information;

    sendRequest(request);
}

void ChatClient::getHistory(const QString &groupId) {
    QJsonObject information;
    information["username"] = username;
    information["group_id"] = groupId;

    QJsonObject request;
    request["action"] = "get_history";
    request["information"] = information;

    sendRequest(request);
}

void ChatClient::sendRequest(const QJsonObject &request) {
    QJsonDocument doc(request);
    QByteArray jsonData = doc.toJson(QJsonDocument::Compact);

    QByteArray lengthPrefix;
    QDataStream stream(&lengthPrefix, QIODevice::WriteOnly);
    stream.setByteOrder(QDataStream::BigEndian);
    stream << (quint32)jsonData.size();

    QByteArray completeMessage = lengthPrefix + jsonData;
    emit sendDataSignal(completeMessage);
}

void ChatClient::handleNetworkData(const QByteArray &data) {
    QJsonDocument doc = QJsonDocument::fromJson(data);
    if (!doc.isNull()) {
        handleResponse(doc.object());
    }
}

void ChatClient::handleNetworkError(const QString &error) {
    qDebug() << "Network error:" << error;
}

void ChatClient::handleResponse(const QJsonObject &response) {
    QString status = response["status"].toString();

    if (response.contains("type") && response["type"].toString() == "new_message") {
        QJsonObject messageData = response["message_data"].toObject();
        QString sender = messageData["sender"].toString();
        QString message = messageData["message"].toString();
        emit messageReceived(sender, message);
    }
    else if (response.contains("messages")) {
        emit historyReceived(response["messages"].toArray());
    }
    else if (status == "success") {
        if (response.contains("group_id")) {
            currentGroupId = response["group_id"].toString();
            emit chatCreated(currentGroupId);
            getHistory(currentGroupId);
        }
        else if (response["message"].toString().contains("Login successful")) {
            emit loginSuccess(response["message"].toString());
        }
        else if (response["message"].toString().contains("Registration successful")) {
            emit registerSuccess(response["message"].toString());
        }
    }
    else if (status == "error") {
        if (response["message"].toString().contains("Username already exists")) {
            emit registerError(response["message"].toString());
        }
    }
}
