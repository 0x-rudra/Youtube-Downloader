import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Qt5Compat.GraphicalEffects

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
    property bool sidebarExpanded: true
    property bool working: false
    property bool paused: false
    property bool cancelling: false
    property real fraction: 0
    property string statusText: "Ready to download"
    property string previewTitle: "Paste a URL to preview your video"
    property string previewMeta: "Video information will appear here"
    property var sizeEstimates: ({})
    property string thumbnailUrl: ""
    property string errorText: ""
    property var lastDownload: null
    property bool canRetry: false

    function startDownload() {
        const request = lastDownload
        canRetry = false
        errorText = ""
        statusText = "Connecting…"
        fraction = 0
        working = true
        backend.start(request.url, request.folder, request.media, request.quality,
                      request.format, request.filename, request.subtitles, request.playlist)
    }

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
    component SvgIcon: Item {
        property alias source: glyph.source
        property color tint: win.ink
        implicitWidth: 20
        implicitHeight: 20
        Image {
            id: glyph
            anchors.fill: parent
            sourceSize.width: width * 2
            sourceSize.height: height * 2
            visible: false
        }
        ColorOverlay { anchors.fill: parent; source: glyph; color: parent.tint }
    }
    component HoverTip: ToolTip {
        delay: 450
        timeout: -1
        padding: 9
        palette.toolTipText: win.ink
        background: Rectangle { radius: 8; color: win.surface; border.color: win.edge }
    }
    component PillButton: Button {
        id: btn
        property bool primary: false
        property bool selected: false
        property bool destructive: false
        readonly property color labelColor: primary ? "white"
            : destructive ? (win.dark ? "#FFAAA4" : "#9D2424") : win.ink
        implicitHeight: 43
        implicitWidth: 106
        font.pixelSize: 13
        font.bold: primary || selected || destructive
        hoverEnabled: true
        contentItem: Item {
            Row {
                anchors.centerIn: parent
                spacing: 7
                SvgIcon {
                    anchors.verticalCenter: parent.verticalCenter
                    source: btn.icon.source
                    visible: btn.icon.source.toString() !== ""
                    width: 16; height: 16
                    tint: btn.labelColor
                }
                Text {
                    anchors.verticalCenter: parent.verticalCenter
                    text: btn.text; color: btn.labelColor
                    font: btn.font
                    visible: text !== ""
                }
            }
        }
        background: Rectangle {
            radius: 13
            color: {
                if (btn.destructive)
                    return btn.down ? (win.dark ? "#5A2E2B" : "#F8CECA")
                         : btn.hovered && btn.enabled ? (win.dark ? "#462A28" : "#FDE9E6") : "transparent"
                if (btn.primary)
                    return btn.hovered ? Qt.lighter(win.red, 1.18) : win.red
                if (btn.selected)
                    return win.dark ? "#54302D" : "#FFE6A1"
                return btn.hovered ? (win.dark ? "#423A37" : "#FFF1D8") : win.field
            }
            border.color: btn.visualFocus ? win.ink : btn.primary ? win.red : btn.destructive && btn.enabled ? btn.labelColor : win.edge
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
    component ChoiceLabel: RowLayout {
        property string label
        property string size
        property font labelFont
        spacing: 14
        Text { Layout.fillWidth: true; text: label; font: labelFont; color: win.ink; elide: Text.ElideRight }
        Text { visible: size !== ""; text: "≈ " + size; font: labelFont; color: win.muted }
    }
    component Choice: ComboBox {
        id: combo
        property var optionSize: function(value) { return "" }
        property real menuWidth: width
        implicitHeight: 46
        font.pixelSize: 13
        leftPadding: 13
        rightPadding: enabled ? 34 : 13
        contentItem: ChoiceLabel { label: combo.displayText; size: combo.optionSize(combo.currentText); labelFont: combo.font }
        background: Rectangle { radius: 12; color: win.field; border.color: win.edge }
        indicator: SvgIcon { visible: combo.enabled; source: "icons/chevron-down.svg"; width: 16; height: 16; anchors.right: parent.right; anchors.rightMargin: 10; anchors.verticalCenter: parent.verticalCenter }
        delegate: ItemDelegate {
            width: ListView.view ? ListView.view.width : combo.width
            height: 36
            contentItem: ChoiceLabel { label: modelData; size: combo.optionSize(label); labelFont: combo.font }
            background: Rectangle { color: highlighted ? (win.dark ? "#54302D" : "#FFE6A1") : win.surface }
        }
        popup: Popup {
            x: combo.width - width; y: combo.height + 3; width: combo.menuWidth
            implicitHeight: Math.min(combo.count * 36, 252) + topPadding + bottomPadding
            padding: 4
            background: Rectangle { color: win.surface; radius: 12; border.color: win.edge }
            contentItem: ListView {
                clip: true
                model: combo.delegateModel
                currentIndex: combo.highlightedIndex
                ScrollBar.vertical: ScrollBar {}
            }
        }
    }
    component NavButton: Button {
        id: nav
        property int target: 0
        Layout.fillWidth: true
        implicitHeight: 48
        hoverEnabled: true
        contentItem: Item {
            Row {
                x: win.sidebarExpanded ? 9 : (parent.width - width) / 2
                anchors.verticalCenter: parent.verticalCenter
                spacing: 11
                SvgIcon { source: nav.icon.source }
                Txt { text: nav.text; visible: win.sidebarExpanded; font.bold: win.page === nav.target }
            }
        }
        background: Rectangle { radius: 12; color: win.page === nav.target ? (win.dark ? "#71302C" : win.yellow) : (nav.hovered ? (win.dark ? "#423A37" : "#FFF2D6") : "transparent"); border.color: nav.visualFocus ? win.ink : nav.hovered || win.page === nav.target ? win.edge : "transparent"; Behavior on color { ColorAnimation { duration: 150 } } }
        HoverTip { visible: nav.hovered && !win.sidebarExpanded; text: nav.text }
        onClicked: win.page = target
    }

    // Restrained liquid highlights: rendered locally, no compositor-dependent blur.
    Rectangle { anchors.fill: parent; color: win.dark ? "#1C1C1C" : "#FFFFFF" }
    Rectangle { width: 550; height: 340; radius: 170; x: win.width - 390; y: -180; rotation: -24; color: win.dark ? "#36201E" : "#FFF1CF"; opacity: 0.85 }
    Rectangle { width: 300; height: 420; radius: 150; x: -150; y: win.height - 240; rotation: 26; color: win.dark ? "#382322" : "#FFF3D7"; opacity: 0.6 }

    RowLayout {
        anchors.fill: parent; anchors.margins: 20; spacing: 18
        GlassCard {
            Layout.preferredWidth: win.sidebarExpanded ? 210 : 68
            Layout.fillHeight: true
            clip: true
            color: win.dark ? "#2B2726" : "#FFFAF5"
            ColumnLayout {
                anchors.fill: parent; anchors.margins: 10; spacing: 7
                RowLayout { Layout.fillWidth: true; Layout.topMargin: 6; Layout.bottomMargin: 20; spacing: 8
                    PillButton {
                        id: toggleSidebar
                        implicitWidth: 46
                        icon.source: win.sidebarExpanded ? "icons/panel-left-close.svg" : "icons/panel-left-open.svg"
                        Accessible.name: win.sidebarExpanded ? "Collapse menu" : "Expand menu"
                        onClicked: win.sidebarExpanded = !win.sidebarExpanded
                        HoverTip { visible: toggleSidebar.hovered; text: toggleSidebar.Accessible.name }
                    }
                    Txt { text: "YT Downloader"; visible: win.sidebarExpanded; font.pixelSize: 15; font.bold: true }
                }
                NavButton { text: "Download"; icon.source: "icons/download.svg"; target: 0 }
                NavButton { text: "History"; icon.source: "icons/history.svg"; target: 1 }
                NavButton { text: "About"; icon.source: "icons/info.svg"; target: 2 }
                Item { Layout.fillHeight: true }
                ColumnLayout {
                    visible: win.sidebarExpanded
                    Layout.fillWidth: true
                    spacing: 8
                    Txt { text: "Appearance"; color: win.muted; font.pixelSize: 12 }
                    Rectangle {
                        Layout.fillWidth: true; implicitHeight: 46; radius: 15
                        color: win.field; border.color: win.edge
                        Rectangle {
                            width: (parent.width - 8) / 2
                            height: parent.height - 8
                            x: win.dark ? 4 + width : 4
                            y: 4; radius: 11
                            color: win.dark ? "#5C3631" : "#FFE3A1"
                            Behavior on x { NumberAnimation { duration: 160; easing.type: Easing.OutCubic } }
                        }
                        RowLayout {
                            anchors.fill: parent; anchors.margins: 4; spacing: 0
                            Repeater {
                                model: ["Light", "Dark"]
                                Button {
                                    required property int index
                                    required property string modelData
                                    Layout.fillWidth: true; Layout.fillHeight: true
                                    text: modelData
                                    readonly property bool selected: (index === 1) === win.dark
                                    onClicked: { if (!selected) backend.toggleTheme() }
                                    contentItem: Txt {
                                        text: parent.text
                                        color: parent.selected ? win.ink : win.muted
                                        font.bold: parent.selected
                                        horizontalAlignment: Text.AlignHCenter
                                        verticalAlignment: Text.AlignVCenter
                                    }
                                    background: Rectangle {
                                        radius: 11; color: "transparent"
                                        border.color: parent.visualFocus ? win.ink : "transparent"
                                    }
                                }
                            }
                        }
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
                                SvgIcon { anchors.centerIn: parent; source: "icons/play.svg"; tint: win.red; width: 30; height: 30 }
                            }
                        }
                        RowLayout { Layout.fillWidth: true; Layout.topMargin: 15; spacing: 9
                            Field { id: url; Layout.fillWidth: true; placeholderText: "Paste YouTube video or playlist URL here…"; onAccepted: backend.preview(text, playlist.checked); onTextChanged: { backend.invalidatePreview(); win.sizeEstimates = ({}); win.previewTitle = "Preview"; win.previewMeta = ""; win.thumbnailUrl = "" } }
                            PillButton { text: "Paste"; onClicked: { url.text = backend.clipboardText(); if (url.text) backend.preview(url.text, playlist.checked) } }
                            PillButton { text: "Fetch"; primary: true; onClicked: { win.previewTitle = "Loading preview…"; backend.preview(url.text, playlist.checked) } }
                        }
                        GlassCard {
                            Layout.fillWidth: true; implicitHeight: 148
                            RowLayout { anchors.fill: parent; anchors.margins: 15; spacing: 17
                                Rectangle { Layout.preferredWidth: 210; Layout.fillHeight: true; radius: 13; color: win.dark ? "#40302F" : "#FFE6B9"; clip: true
                                    Image { anchors.fill: parent; source: win.thumbnailUrl; fillMode: Image.PreserveAspectCrop; visible: status === Image.Ready }
                                    SvgIcon { anchors.centerIn: parent; source: "icons/play.svg"; tint: win.red; width: 38; height: 38; visible: win.thumbnailUrl === "" }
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
                                    PillButton { text: "Video"; icon.source: "icons/play.svg"; selected: media.currentIndex === 0; onClicked: media.currentIndex = 0 }
                                    PillButton { text: "Audio"; icon.source: "icons/music.svg"; selected: media.currentIndex === 1; onClicked: media.currentIndex = 1 }
                                }
                                Choice { id: media; visible: false; model: ["Video", "Audio"] }
                            }
                            ColumnLayout { Layout.fillWidth: true; spacing: 7
                                Txt { text: media.currentIndex === 0 ? "Quality" : "Bitrate"; font.bold: true }
                                Choice {
                                    id: quality
                                    Layout.fillWidth: true
                                    model: media.currentIndex === 0 ? backend.qualities
                                         : format.currentText === "mp3" ? backend.audioQualities
                                         : format.currentText === "original" ? ["Source"]
                                         : format.currentText === "wav" ? ["Uncompressed"] : ["Best"]
                                    onModelChanged: currentIndex = 0
                                    enabled: media.currentIndex === 0 || format.currentText === "mp3"
                                    optionSize: function(value) {
                                        const key = (media.currentIndex === 0 ? "Video" : format.currentText) + ":" + value
                                        return win.sizeEstimates[key] || ""
                                    }
                                }
                            }
                            ColumnLayout { Layout.fillWidth: true; spacing: 7
                                Txt { text: "Format"; font.bold: true }
                                Choice {
                                    id: format
                                    Layout.fillWidth: true
                                    model: media.currentIndex === 0 ? ["auto", "mp4", "webm", "mkv"] : ["mp3", "original", "m4a", "wav"]
                                    onModelChanged: currentIndex = 0
                                    optionSize: function(value) {
                                        let key = value + ":Best"
                                        if (media.currentIndex === 0)
                                            key = "Video:" + quality.currentText
                                        else if (value === "mp3" && currentText === "mp3")
                                            key = "mp3:" + quality.currentText
                                        else if (value === "original")
                                            key = "original:Source"
                                        else if (value === "wav")
                                            key = "wav:Uncompressed"
                                        return win.sizeEstimates[key] || ""
                                    }
                                }
                            }
                        }
                        RowLayout { Layout.fillWidth: true; spacing: 12
                            ColumnLayout { Layout.fillWidth: true; spacing: 6
                                Txt { text: "Save to"; font.bold: true }
                                Field { id: destination; Layout.fillWidth: true; text: backend.defaultFolder }
                            }
                            Choice {
                                Layout.alignment: Qt.AlignBottom
                                Layout.preferredWidth: 144
                                visible: count > 0
                                model: backend.recentFolders
                                displayText: "Recent folders"
                                menuWidth: destination.width + width + 12
                                onActivated: destination.text = currentText
                            }
                            PillButton { text: "Browse"; Layout.alignment: Qt.AlignBottom; onClicked: backend.browseFolder(destination.text) }
                        }
                        RowLayout { Layout.fillWidth: true; spacing: 16
                            CheckBox { id: subtitles; text: "Download English subtitles (if available)"; checked: false
                                palette.text: win.ink; palette.highlight: win.red }
                            CheckBox { id: playlist; text: "Playlist"; palette.text: win.ink; palette.highlight: win.red
                                onClicked: {
                                    win.sizeEstimates = ({})
                                    if (url.text) backend.preview(url.text, checked)
                                }
                            }
                        }
                        RowLayout { Layout.fillWidth: true
                            Txt { text: "Filename (optional)"; color: win.muted }
                            Field { id: filename; Layout.fillWidth: true; placeholderText: "Use original video title" }
                        }
                        RowLayout { Layout.fillWidth: true
                            Item { Layout.fillWidth: true }
                            PillButton { text: working ? "Downloading…" : "Download"; icon.source: "icons/download.svg"; primary: true; implicitWidth: 270; implicitHeight: 51; enabled: !working
                                onClicked: {
                                    win.lastDownload = {
                                        url: url.text,
                                        folder: destination.text.trim() || backend.defaultFolder,
                                        media: media.currentText,
                                        quality: quality.currentText,
                                        format: format.currentText,
                                        filename: filename.text,
                                        subtitles: subtitles.checked,
                                        playlist: playlist.checked
                                    }
                                    win.startDownload()
                                }
                            }
                            Item { Layout.fillWidth: true }
                        }
                        GlassCard { Layout.fillWidth: true; implicitHeight: 116
                            ColumnLayout { anchors.fill: parent; anchors.margins: 15; spacing: 8
                                RowLayout { Layout.fillWidth: true
                                    Txt { text: win.cancelling ? "Cancelling…" : win.paused ? "Paused" : win.statusText; font.bold: true; Layout.fillWidth: true; elide: Text.ElideRight }
                                    Txt { text: Math.round(win.fraction * 100) + "%"; color: win.muted }
                                }
                                Rectangle { Layout.fillWidth: true; height: 8; radius: 4; color: win.dark ? "#4B4340" : "#EAE0D4"
                                    Rectangle { width: parent.width * win.fraction; height: parent.height; radius: 4; color: win.red; Behavior on width { NumberAnimation { duration: 220 } } }
                                }
                                RowLayout { Layout.fillWidth: true; spacing: 8
                                    Txt { text: win.errorText; color: win.red; Layout.fillWidth: true; elide: Text.ElideRight }
                                    PillButton { text: "Retry"; primary: true; implicitHeight: 38; visible: win.canRetry && !win.working; onClicked: win.startDownload() }
                                    PillButton { text: win.paused ? "Resume" : "Pause"; implicitHeight: 38; visible: win.working; enabled: !win.cancelling; onClicked: { win.paused = !win.paused; backend.setPaused(win.paused) } }
                                    PillButton {
                                        text: win.cancelling ? "Cancelling…" : "Cancel download"
                                        destructive: true
                                        implicitWidth: 144
                                        implicitHeight: 38
                                        visible: win.working
                                        enabled: !win.cancelling
                                        onClicked: {
                                            win.cancelling = true
                                            backend.stop()
                                        }
                                    }
                                    PillButton { text: "Open folder"; implicitHeight: 38; onClicked: backend.openFolder(destination.text) }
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
                                    Rectangle { width: 42; height: 42; radius: 12; color: win.dark ? "#53312D" : "#FFE6A1"; SvgIcon { anchors.centerIn: parent; source: "icons/download.svg"; tint: win.red } }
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
                            SvgIcon { source: "icons/history.svg"; tint: win.red; implicitWidth: 44; implicitHeight: 44; Layout.alignment: Qt.AlignHCenter }
                            Txt { text: "No downloads yet"; font.pixelSize: 20; font.bold: true; Layout.alignment: Qt.AlignHCenter }
                            Txt { text: "Your completed downloads will appear here."; color: win.muted; Layout.alignment: Qt.AlignHCenter }
                        }
                    }
                }
                Flickable {
                    id: aboutPage
                    clip: true
                    contentWidth: width
                    contentHeight: aboutContent.implicitHeight + 24
                    boundsBehavior: Flickable.StopAtBounds
                    ScrollBar.vertical: ScrollBar {}

                    ColumnLayout {
                        id: aboutContent
                        width: Math.min(aboutPage.width - 24, 820)
                        x: (aboutPage.width - width) / 2
                        y: 10
                        spacing: 16

                        GlassCard {
                            Layout.fillWidth: true
                            implicitHeight: aboutHero.implicitHeight + 48
                            gradient: Gradient {
                                GradientStop { position: 0; color: win.dark ? "#452A28" : "#FFF0D8" }
                                GradientStop { position: 1; color: win.surface }
                            }
                            RowLayout {
                                id: aboutHero
                                anchors.fill: parent
                                anchors.margins: 24
                                spacing: 20

                                Rectangle {
                                    Layout.preferredWidth: 62
                                    Layout.preferredHeight: 62
                                    radius: 18
                                    color: win.red
                                    SvgIcon {
                                        anchors.centerIn: parent
                                        source: "icons/play.svg"
                                        width: 30; height: 30
                                        tint: "white"
                                    }
                                }
                                ColumnLayout {
                                    Layout.fillWidth: true
                                    spacing: 5
                                    Txt { text: "YT Downloader"; font.pixelSize: 32; font.bold: true }
                                    Txt {
                                        Layout.fillWidth: true
                                        text: "A modern, lightweight desktop application for downloading YouTube videos and audio with ease."
                                        wrapMode: Text.WordWrap
                                        color: win.muted
                                    }
                                }
                            }
                        }

                        GlassCard {
                            Layout.fillWidth: true
                            implicitHeight: developerContent.implicitHeight + 48
                            ColumnLayout {
                                id: developerContent
                                anchors.fill: parent
                                anchors.margins: 24
                                spacing: 10

                                Txt { text: "About the Developer"; color: win.muted }
                                Txt { text: "Rudransha Gupta"; font.pixelSize: 23; font.bold: true }
                                Txt {
                                    Layout.fillWidth: true
                                    text: "A Computer Science student and aspiring software developer passionate about building modern, efficient, and user-friendly applications."
                                    wrapMode: Text.WordWrap
                                }
                                Txt {
                                    Layout.fillWidth: true
                                    text: "I enjoy exploring new technologies, creating intuitive interfaces, and turning ideas into practical software solutions."
                                    wrapMode: Text.WordWrap
                                    color: win.muted
                                }
                                Rectangle { Layout.fillWidth: true; Layout.topMargin: 4; implicitHeight: 1; color: win.edge }
                                Txt { text: "Connect With Me"; font.bold: true; Layout.topMargin: 4 }
                                Flow {
                                    Layout.fillWidth: true
                                    spacing: 8
                                    Repeater {
                                        model: [
                                            { label: "GitHub", url: "https://github.com/0x-rudra" },
                                            { label: "LinkedIn", url: "https://www.linkedin.com/in/rudransha-gupta-6b8051296" },
                                            { label: "X", url: "https://x.com/0x_rudra3000" },
                                            { label: "Reddit", url: "https://www.reddit.com/u/rudransha_957" }
                                        ]
                                        PillButton {
                                            required property var modelData
                                            text: modelData.label
                                            implicitHeight: 36
                                            onClicked: Qt.openUrlExternally(modelData.url)
                                        }
                                    }
                                }
                            }
                        }

                        GlassCard {
                            Layout.fillWidth: true
                            implicitHeight: releaseContent.implicitHeight + 48
                            RowLayout {
                                id: releaseContent
                                anchors.fill: parent
                                anchors.margins: 24
                                spacing: 20
                                ColumnLayout {
                                    Layout.fillWidth: true
                                    spacing: 6
                                    Txt { text: "Updates & Releases"; font.pixelSize: 18; font.bold: true }
                                    Txt {
                                        Layout.fillWidth: true
                                        text: "For the latest updates, new features, bug fixes, and upcoming releases, visit the project's GitHub repository."
                                        color: win.muted
                                        wrapMode: Text.WordWrap
                                    }
                                }
                                PillButton {
                                    text: "GitHub repository"
                                    primary: true
                                    implicitWidth: 150
                                    onClicked: Qt.openUrlExternally("https://github.com/0x-rudra/Youtube-Downloader")
                                }
                            }
                        }

                        Txt {
                            Layout.fillWidth: true
                            text: "Designed & Developed by Rudransha Gupta"
                            horizontalAlignment: Text.AlignHCenter
                            font.italic: true
                            color: win.muted
                        }
                        Txt {
                            Layout.fillWidth: true
                            text: "Made with passion for clean design and better software."
                            horizontalAlignment: Text.AlignHCenter
                            font.bold: true
                            color: win.muted
                        }
                    }
                }
            }
        }
    }
    Dialog { id: clearDialog; width: 380; title: "Clear history?"; modal: true; anchors.centerIn: parent; standardButtons: Dialog.Yes | Dialog.No
        onAccepted: backend.clearHistory()
        contentItem: Label { text: "This removes history entries, not downloaded files."; wrapMode: Text.WordWrap }
    }
    Connections { target: backend
        function onPreviewReady(title, details, thumbnail, estimates) { win.previewTitle = title; win.previewMeta = details; win.thumbnailUrl = thumbnail; win.sizeEstimates = estimates }
        function onPreviewFailed(message) { win.previewTitle = "Preview unavailable"; win.previewMeta = message; win.thumbnailUrl = ""; win.sizeEstimates = ({}) }
        function onProgressChanged(status, progress) { win.working = true; win.statusText = status; if (progress >= 0) win.fraction = Math.max(0, Math.min(1, progress)) }
        function onFinished(outcome, message) {
            win.working = false
            win.paused = false
            win.cancelling = false
            win.canRetry = outcome === "failed" && win.lastDownload !== null
            win.statusText = outcome === "complete" ? "Download complete" : outcome === "stopped" ? "Download cancelled" : "Download failed"
            if (outcome === "complete") win.fraction = 1
            win.errorText = message
        }
        function onDirectoryChanged(path) { destination.text = path }
    }
}
