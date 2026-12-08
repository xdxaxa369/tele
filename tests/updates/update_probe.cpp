#include "tele/tele_quantum_update_feed.h"
#include "tele/tele_quantum_update_files.h"

#include <QtCore/QCoreApplication>
#include <QtCore/QFile>

#include <cstdio>

namespace {

QByteArray Read(const QString &path) {
    auto file = QFile(path);
    if (!file.open(QIODevice::ReadOnly)) {
        qFatal("Could not open test input: %s", qPrintable(path));
    }
    return file.readAll();
}

int Reject(const QString &error) {
    std::fprintf(stderr, "%s\n", qPrintable(error));
    return 1;
}

}

int main(int argc, char *argv[]) {
    const auto app = QCoreApplication(argc, argv);
    const auto args = app.arguments();
    if (args.size() < 4) return 2;
    auto error = QString();
    const auto release = Tele::VerifyQuantumUpdateFeed(Read(args[2]), Read(args[3]), &error);
    if (!release) return Reject(error);
    const auto command = args[1];
    if (command == "verify" && args.size() == 4) {
        std::puts(qPrintable(release->tag));
    } else if (command == "action" && args.size() == 6) {
        switch (Tele::QuantumUpdateFor(*release, args[4].toUInt(), args[5].toUInt())) {
        case Tele::QuantumUpdateAction::Latest: std::puts("latest"); break;
        case Tele::QuantumUpdateAction::CheckHelper: std::puts("check-helper"); break;
        case Tele::QuantumUpdateAction::Install: std::puts("install"); break;
        }
    } else if (command == "stage" && args.size() == 7) {
        error = Tele::StageQuantumUpdate(args[4], Read(args[6]), *release, args[5] == "helper");
    } else if (command == "install" && args.size() == 6) {
        error = Tele::InstallQuantumUpdate(args[4], *release, args[5] == "helper");
    } else {
        return 2;
    }
    return error.isEmpty() ? 0 : Reject(error);
}
