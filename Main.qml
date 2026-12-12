import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ApplicationWindow {
    id: win
    visible: true
    width: 1240; height: 820
    minimumWidth: 1000; minimumHeight: 700
    title: "YT Downloader"
    color: dark ? "#1C1C1C" : "#FFFFFF"
    property bool dark: backend.theme === "dark"
    property color ink: dark ? "#EDE6D8" : "#24201B"
    property color muted: dark ? "#B4AA9F" : "#665E55"
    property color red: dark ? "#B3261E" : "#C62828"
    property color yellow: "#FFD13A"
    property color surface: dark ? "#282524" : "#FFFFFF"
    property color edge: dark ? "#5B514E" : "#E6D8C9"
    property color field: dark ? "#302B29" : "#FFF9F0"
    property int page: 0
    property bool working: false
    property bool paused: false
    property real fraction: 0
    property string statusText: "Ready to download"
    property string previewTitle: "Paste a URL to preview your video"
    property string previewMeta: "Video information will appear here"
    property string thumbnailUrl: ""
    property string errorText: ""

    component GlassCard: Rectangle {
        radius: 22
        color: win.surface
        border.color: win.edge
        border.width: 1
        Rectangle { anchors.fill: parent; anchors.margins: 1; radius: parent.radius - 1; color: "transparent"; border.color: win.dark ? "#30FFFFFF" : "#99FFFFFF"; border.width: 1 }
    }
    component Txt: Text {
        color: win.ink
        font.family: "Noto Sans"
        font.pixelSize: 14
        renderType: Text.QtRendering
    }
    component PillButton: Button {
        id: btn
        property bool primary: false
        property bool selected: false
        implicitHeight: 43
        implicitWidth: 106
        font.pixelSize: 13
        font.bold: primary || selected
        hoverEnabled: true
        contentItem: Text {
            text: btn.text; color: btn.primary ? "#FFFFFF" : win.ink
            font: btn.font; horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter
        }
        background: Rectangle {
            radius: 13
            color: btn.primary ? win.red : (btn.selected ? (win.dark ? "#54302D" : "#FFE6A1") : (btn.hovered ? (win.dark ? "#423A37" : "#FFF1D8") : win.field))
            border.color: btn.primary ? win.red : win.edge
            border.width: 1
            Behavior on color { ColorAnimation { duration: 180 } }
        }
    }
    component Field: TextField {
        color: win.ink; placeholderTextColor: win.muted
        font.pixelSize: 14
        selectByMouse: true
        implicitHeight: 46
        leftPadding: 15; rightPadding: 15
        background: Rectangle { radius: 13; color: win.field; border.color: parent.activeFocus ? win.red : win.edge; border.width: parent.activeFocus ? 2 : 1 }
    }
    component Choice: ComboBox {
        id: combo
        implicitHeight: 46
        font.pixelSize: 13
        contentItem: Text { leftPadding: 13; rightPadding: 25; text: combo.displayText; color: win.ink; font: combo.font; verticalAlignment: Text.AlignVCenter; elide: Text.ElideRight }
        background: Rectangle { radius: 12; color: win.field; border.color: win.edge }
        indicator: Text { text: "⌄"; color: win.ink; font.pixelSize: 19; anchors.right: parent.right; anchors.rightMargin: 12; anchors.verticalCenter: parent.verticalCenter }
        delegate: ItemDelegate {
            width: combo.width
            contentItem: Text { text: modelData; color: win.ink; font.pixelSize: 13; verticalAlignment: Text.AlignVCenter }
            background: Rectangle { color: highlighted ? (win.dark ? "#54302D" : "#FFE6A1") : win.surface }
        }
        popup: Popup {
            y: combo.height + 3; width: combo.width; implicitHeight: contentItem.implicitHeight + 8
            padding: 4
            background: Rectangle { color: win.surface; radius: 12; border.color: win.edge }
            contentItem: ListView { clip: true; implicitHeight: contentHeight; model: combo.popup.visible ? combo.delegateModel : null; currentIndex: combo.highlightedIndex }
        }
    }
    component NavButton: Button {
        id: nav
        property int target: 0
        width: parent.width
        height: 51
        hoverEnabled: true
        contentItem: Text { text: nav.text; leftPadding: 18; color: win.page === nav.target ? (win.dark ? "#FFFFFF" : "#1C1C1C") : win.ink; font.pixelSize: 15; font.bold: win.page === nav.target; verticalAlignment: Text.AlignVCenter }
        background: Rectangle { radius: 14; color: win.page === nav.target ? (win.dark ? "#71302C" : win.yellow) : (nav.hovered ? (win.dark ? "#37302F" : "#FFF2D6") : "transparent"); border.color: win.page === nav.target ? win.edge : "transparent"; Behavior on color { ColorAnimation { duration: 170 } } }
        onClicked: win.page = target
    }

    // Restrained liquid highlights: rendered locally, no compositor-dependent blur.
    Rectangle { anchors.fill: parent; color: win.dark ? "#1C1C1C" : "#FFFFFF" }
    Rectangle { width: 550; height: 340; radius: 170; x: win.width - 390; y: -180; rotation: -24; color: win.dark ? "#36201E" : "#FFF1CF"; opacity: 0.85 }
    Rectangle { width: 300; height: 420; radius: 150; x: -150; y: win.height - 240; rotation: 26; color: win.dark ? "#382322" : "#FFF3D7"; opacity: 0.6 }

    RowLayout {
        anchors.fill: parent; anchors.margins: 20; spacing: 18
        GlassCard {
            Layout.preferredWidth: 210; Layout.fillHeight: true
            color: win.dark ? "#2B2726" : "#FFFAF5"
            ColumnLayout {
                anchors.fill: parent; anchors.margins: 17; spacing: 7
                RowLayout { Layout.topMargin: 14; Layout.bottomMargin: 40; spacing: 9
                    Rectangle { width: 34; height: 28; radius: 9; color: win.red; Txt { anchors.centerIn: parent; text: "▶"; color: "white"; font.pixelSize: 16 } }
                    Txt { text: "YT Downloader"; font.pixelSize: 17; font.bold: true }
                }
                NavButton { text: "⇩    Download"; target: 0 }
                NavButton { text: "◷    History"; target: 1 }
                NavButton { text: "ⓘ    About"; target: 2 }
                Item { Layout.fillHeight: true }
                Rectangle {
                    Layout.fillWidth: true; height: 48; radius: 24
                    color: win.field; border.color: win.edge
                    RowLayout { anchors.fill: parent; anchors.margins: 4; spacing: 3
                        PillButton { Layout.fillWidth: true; implicitWidth: 0; implicitHeight: 39; text: "☀"; selected: !win.dark; onClicked: { if (win.dark) backend.toggleTheme() } }
                        PillButton { Layout.fillWidth: true; implicitWidth: 0; implicitHeight: 39; text: "☾"; selected: win.dark; onClicked: { if (!win.dark) backend.toggleTheme() } }
                    }
                }
            }
        }
        Item {
            Layout.fillWidth: true; Layout.fillHeight: true
            StackLayout {
                anchors.fill: parent; currentIndex: win.page
                // Download page
                Flickable {
                    contentWidth: width; contentHeight: downloadColumn.implicitHeight + 30
                    clip: true; boundsBehavior: Flickable.StopAtBounds
                    ScrollBar.vertical: ScrollBar {}
                    ColumnLayout {
                        id: downloadColumn
                        width: parent.width - 12; spacing: 15
                        RowLayout { Layout.fillWidth: true; Layout.topMargin: 8
                            ColumnLayout { spacing: 4
                                Txt { text: "YouTube Downloader"; font.pixelSize: 30; font.bold: true }
                                Txt { text: "Download videos and audio in high quality"; color: win.muted }
                            }
                            Item { Layout.fillWidth: true }
                            Rectangle { width: 62; height: 58; radius: 19; color: win.dark ? "#51302D" : "#FFE3AA"; border.color: win.edge
                                Txt { anchors.centerIn: parent; text: "▶"; color: win.red; font.pixelSize: 29 }
                            }
                        }
                        RowLayout { Layout.fillWidth: true; Layout.topMargin: 15; spacing: 9
                            Field { id: url; Layout.fillWidth: true; placeholderText: "Paste YouTube video or playlist URL here…"; onAccepted: backend.preview(text); onTextChanged: { backend.invalidatePreview(); win.previewTitle = "Preview"; win.previewMeta = ""; win.thumbnailUrl = "" } }
                            PillButton { text: "Paste"; onClicked: { url.text = backend.clipboardText(); if (url.text) backend.preview(url.text) } }
                            PillButton { text: "Fetch"; primary: true; onClicked: { win.previewTitle = "Loading preview…"; backend.preview(url.text) } }
                        }
                        GlassCard {
                            Layout.fillWidth: true; implicitHeight: 148
                            RowLayout { anchors.fill: parent; anchors.margins: 15; spacing: 17
                                Rectangle { Layout.preferredWidth: 210; Layout.fillHeight: true; radius: 13; color: win.dark ? "#40302F" : "#FFE6B9"; clip: true
                                    Image { anchors.fill: parent; source: win.thumbnailUrl; fillMode: Image.PreserveAspectCrop; visible: status === Image.Ready }
                                    Txt { anchors.centerIn: parent; text: "▶"; font.pixelSize: 42; color: win.red; visible: win.thumbnailUrl === "" }
                                }
                                ColumnLayout { Layout.fillWidth: true; spacing: 10
                                    Txt { Layout.fillWidth: true; text: win.previewTitle; font.pixelSize: 17; font.bold: true; wrapMode: Text.Wrap }
                                    Txt { Layout.fillWidth: true; text: win.previewMeta; color: win.muted; wrapMode: Text.Wrap }
                                }
                            }
                        }
                        RowLayout { Layout.fillWidth: true; spacing: 13
                            ColumnLayout { Layout.fillWidth: true; spacing: 7
                                Txt { text: "Type"; font.bold: true }
                                RowLayout { spacing: 6
                                    PillButton { text: "▷  Video"; selected: media.currentIndex === 0; onClicked: media.currentIndex = 0 }
                                    PillButton { text: "♫  Audio"; selected: media.currentIndex === 1; onClicked: media.currentIndex = 1 }
                                }
                                Choice { id: media; visible: false; model: ["Video", "Audio"] }
                            }
                            ColumnLayout { Layout.fillWidth: true; spacing: 7
                                Txt { text: "Quality"; font.bold: true }
                                Choice { id: quality; Layout.fillWidth: true; model: backend.qualities; enabled: media.currentIndex === 0; opacity: enabled ? 1 : 0.5 }
                            }
                            ColumnLayout { Layout.fillWidth: true; spacing: 7
                                Txt { text: "Format"; font.bold: true }
                                Choice { id: format; Layout.fillWidth: true; model: media.currentIndex === 0 ? ["auto", "mp4", "webm", "mkv"] : ["original", "mp3", "m4a", "wav"] }
                            }
                        }
                        RowLayout { Layout.fillWidth: true; spacing: 12
                            ColumnLayout { Layout.fillWidth: true; spacing: 6
                                Txt { text: "Save to"; font.bold: true }
                                Field { id: destination; Layout.fillWidth: true; text: backend.defaultFolder }
                            }
                            PillButton { text: "Browse"; Layout.alignment: Qt.AlignBottom; onClicked: backend.browseFolder() }
                        }
                        RowLayout { Layout.fillWidth: true; spacing: 16
                            CheckBox { id: subtitles; text: "Download English subtitles (if available)"; checked: false
                                palette.text: win.ink; palette.highlight: win.red }
                            CheckBox { id: playlist; text: "Playlist"; palette.text: win.ink; palette.highlight: win.red }
                        }
                        RowLayout { Layout.fillWidth: true
                            Txt { text: "Filename (optional)"; color: win.muted }
                            Field { id: filename; Layout.fillWidth: true; placeholderText: "Use original video title" }
                        }
                        RowLayout { Layout.fillWidth: true
                            Item { Layout.fillWidth: true }
                            PillButton { text: working ? "Downloading…" : "⇩   Download"; primary: true; implicitWidth: 270; implicitHeight: 51; enabled: !working
                                onClicked: { win.errorText = ""; win.statusText = "Connecting…"; win.fraction = 0; win.working = true; backend.start(url.text, destination.text, media.currentText, quality.currentText, format.currentText, filename.text, subtitles.checked, playlist.checked) }
                            }
                            Item { Layout.fillWidth: true }
                        }
                        GlassCard { Layout.fillWidth: true; implicitHeight: 110
                            ColumnLayout { anchors.fill: parent; anchors.margins: 15; spacing: 8
                                RowLayout { Layout.fillWidth: true
                                    Txt { text: win.statusText; font.bold: true; Layout.fillWidth: true; elide: Text.ElideRight }
                                    Txt { text: Math.round(win.fraction * 100) + "%"; color: win.muted }
                                }
                                Rectangle { Layout.fillWidth: true; height: 8; radius: 4; color: win.dark ? "#4B4340" : "#EAE0D4"
                                    Rectangle { width: parent.width * win.fraction; height: parent.height; radius: 4; color: win.red; Behavior on width { NumberAnimation { duration: 220 } } }
                                }
                                RowLayout { Layout.fillWidth: true
                                    Txt { text: win.errorText; color: win.red; Layout.fillWidth: true; elide: Text.ElideRight }
                                    PillButton { text: win.paused ? "Resume" : "Pause"; implicitHeight: 32; enabled: win.working; onClicked: { win.paused = !win.paused; backend.setPaused(win.paused) } }
                                    PillButton { text: "Stop"; implicitHeight: 32; enabled: win.working; onClicked: backend.stop() }
                                    PillButton { text: "Open folder"; implicitHeight: 32; onClicked: backend.openFolder(destination.text) }
                                }
                            }
                        }
                    }
                }
                // History page
                ColumnLayout { spacing: 17
                    RowLayout { Layout.fillWidth: true; Layout.topMargin: 9
                        ColumnLayout { Txt { text: "Download History"; font.pixelSize: 30; font.bold: true } Txt { text: "Your recent downloads, all in one place"; color: win.muted } }
                        Item { Layout.fillWidth: true }
                        PillButton { text: "Clear history"; onClicked: clearDialog.open() }
                    }
                    GlassCard { Layout.fillWidth: true; Layout.fillHeight: true
                        ListView { id: historyList; anchors.fill: parent; anchors.margins: 15; clip: true; spacing: 9; model: backend.history
                            delegate: Rectangle { width: historyList.width; height: 76; radius: 13; color: win.field; border.color: win.edge
                                RowLayout { anchors.fill: parent; anchors.margins: 12; spacing: 12
                                    Rectangle { width: 42; height: 42; radius: 12; color: win.dark ? "#53312D" : "#FFE6A1"; Txt { anchors.centerIn: parent; text: "⇩"; font.pixelSize: 22; color: win.red } }
                                    ColumnLayout { Layout.fillWidth: true
                                        Txt { Layout.fillWidth: true; text: modelData.filename || "Untitled"; font.bold: true; elide: Text.ElideRight }
                                        Txt { Layout.fillWidth: true; text: modelData.timestamp || ""; color: win.muted; elide: Text.ElideRight }
                                    }
                                    PillButton { text: "Open"; onClicked: backend.openFile(modelData.path || "") }
                                    PillButton { text: "Folder"; onClicked: { var p = modelData.path || ""; backend.openFileFolder(p) } }
                                }
                            }
                        }
                        ColumnLayout { anchors.centerIn: parent; visible: historyList.count === 0; spacing: 12
                            Txt { text: "◷"; font.pixelSize: 52; color: win.red; Layout.alignment: Qt.AlignHCenter }
                            Txt { text: "No downloads yet"; font.pixelSize: 20; font.bold: true; Layout.alignment: Qt.AlignHCenter }
                            Txt { text: "Your completed downloads will appear here."; color: win.muted; Layout.alignment: Qt.AlignHCenter }
                        }
                    }
                }
                // About page — no “Made with PySide6” text
                ColumnLayout { spacing: 20
                    Txt { text: "About"; font.pixelSize: 30; font.bold: true; Layout.topMargin: 9 }
                    GlassCard { Layout.fillWidth: true; implicitHeight: 230
                        ColumnLayout { anchors.centerIn: parent; spacing: 12
                            Rectangle { width: 66; height: 60; radius: 18; color: win.red; Layout.alignment: Qt.AlignHCenter
                                Txt { anchors.centerIn: parent; text: "▶"; font.pixelSize: 28; color: "white" }
                            }
                            Txt { text: "YT Downloader"; font.pixelSize: 26; font.bold: true; Layout.alignment: Qt.AlignHCenter }
                            Txt { text: "A simple, elegant way to save videos and audio."; color: win.muted; Layout.alignment: Qt.AlignHCenter }
                        }
                    }
                    GlassCard { Layout.fillWidth: true; implicitHeight: 160
                        ColumnLayout { anchors.fill: parent; anchors.margins: 24; spacing: 12
                            Txt { text: "About this app"; font.pixelSize: 18; font.bold: true }
                            Txt { text: "Download videos, playlists and audio with quality and format options."; wrapMode: Text.Wrap; Layout.fillWidth: true }
                            Txt { text: "Please respect creators' rights and platform terms."; color: win.muted; wrapMode: Text.Wrap; Layout.fillWidth: true }
                        }
                    }
                    Item { Layout.fillHeight: true }
                }
            }
        }
    }
    Dialog { id: clearDialog; width: 380; title: "Clear history?"; modal: true; anchors.centerIn: parent; standardButtons: Dialog.Yes | Dialog.No
        onAccepted: backend.clearHistory()
        contentItem: Label { text: "This removes history entries, not downloaded files."; wrapMode: Text.WordWrap }
    }
    Connections { target: backend
        function onPreviewReady(title, details, thumbnail) { win.previewTitle = title; win.previewMeta = details; win.thumbnailUrl = thumbnail }
        function onPreviewFailed(message) { win.previewTitle = "Preview unavailable"; win.previewMeta = message; win.thumbnailUrl = "" }
        function onProgressChanged(status, progress) { win.working = true; win.statusText = status; if (progress >= 0) win.fraction = Math.max(0, Math.min(1, progress)) }
        function onFinished(outcome, message) { win.working = false; win.paused = false; win.statusText = outcome === "complete" ? "Download complete" : outcome === "stopped" ? "Download stopped" : "Download failed"; if (outcome === "complete") win.fraction = 1; win.errorText = message }
        function onDirectoryChanged(path) { destination.text = path }
    }
}
