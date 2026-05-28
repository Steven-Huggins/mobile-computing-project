#ifndef CHATCLIENT_H
#define CHATCLIENT_H

#include <QObject>
#include <QTcpSocket>
#include <QDateTime>
#include <QJsonDocument>
#include <QJsonObject>
#include <QJsonArray>
#include <QCryptographicHash>
#include <QThread>
#include <QMutex>
#include <QDebug>

class NetworkWorker : public QObject {
    Q_OBJECT
public:
    explicit NetworkWorker(QObject *parent = nullptr);
    ~NetworkWorker();

public slots:
    void connectToServer();
    void disconnectFromServer();
    void sendData(const QByteArray &data);

private slots:
    void onConnected();
    void onDisconnected();
    void onReadyRead();
    void handleError(QAbstractSocket::SocketError socketError);

signals:
    void connected();
    void disconnected();
    void dataReceived(const QByteArray &data);
    void error(const QString &errorString);

private:
    QTcpSocket *socket;
    quint32 expectedMessageLength = 0;
};

class ChatClient : public QObject {
    Q_OBJECT

public:
    explicit ChatClient(QObject *parent = nullptr);
    ~ChatClient();

    void login(const QString &username, const QString &password);
    void registerUser(const QString &username, const QString &password);
    void createChat(const QStringList &users);
    void sendMessage(const QString &groupId, const QString &message);
    void getHistory(const QString &groupId);

signals:
    void messageReceived(const QString &sender, const QString &message);
    void loginSuccess(const QString &message);
    void registerSuccess(const QString &message);
    void registerError(const QString &message);
    void historyReceived(const QJsonArray &messages);
    void chatCreated(const QString &groupId);
    void connectToServerSignal();
    void sendDataSignal(const QByteArray &data);

private slots:
    void handleNetworkData(const QByteArray &data);
    void handleNetworkError(const QString &error);

private:
    QString generateDynamicKey();
    void sendRequest(const QJsonObject &request);
    void handleResponse(const QJsonObject &response);

    NetworkWorker *worker;
    QThread *workerThread;
    QString username;
    QString currentGroupId;
    QString secretKey;
    QMutex mutex;
};

#endif // CHATCLIENT_H
