#ifndef MAINWINDOW_H
#define MAINWINDOW_H

#include <QMainWindow>
#include <QPushButton>
#include <QLineEdit>
#include <QTextEdit>
#include <QVBoxLayout>
#include <QHBoxLayout>
#include <QMessageBox>
#include <QDateTime>
#include <QLabel>
#include "chatclient.h"

class MainWindow : public QMainWindow {
    Q_OBJECT

public:
    explicit MainWindow(QWidget *parent = nullptr);
    ~MainWindow();

private:
    void setupUI();
    void setupConnections();
    QString encryptMessage(const QString &message);
    QString decryptMessage(const QString &message);

private:
    ChatClient *client;
    QString currentUsername;
    QString currentGroupId;
    QString encryptKey;
    QString decryptKey;

    // UI elements
    QWidget *loginWidget;
    QWidget *chatWidget;
    QLineEdit *usernameInput;
    QLineEdit *passwordInput;
    QPushButton *loginButton;
    QPushButton *registerButton;

    // Chat UI elements
    QPushButton *createGroupChatButton;
    QLineEdit *userInputLine;
    QTextEdit *chatDisplay;
    QLineEdit *messageInput;
    QPushButton *sendButton;
    QLineEdit *encryptKeyInput;
    QLineEdit *decryptKeyInput;

private slots:
    void onLogin();
    void onRegister();
    void onCreateGroupChat();
    void onSendMessage();
    void onMessageReceived(const QString &sender, const QString &message);
    void onLoginSuccess(const QString &message);
    void onRegisterSuccess(const QString &message);
    void onRegisterError(const QString &errorMessage);
    void onHistoryReceived(const QJsonArray &messages);
    void handleNewChat(const QString &groupId);
    void switchToChat();
    void updateEncryptKey();
    void updateDecryptKey();
};

#endif // MAINWINDOW_H
