This package implements the players of audio and video media of the wx
application of SPPAS.

- **sppasBasePlayer** is the base class of all the players. It loads, plays,
pauses, stops and seeks a stream, within a period. It inherits wx.Timer.

- **sppasAudioPlayer** plays an audio stream. Its implementation is chosen at
import time among the available libraries: miniaudio (audiomaplayer.py),
sounddevice (audiosdplayer.py), then PyAudio (audiopyplayer.py).

- **sppasVideoPlayer** plays a video stream read with opencv, and displays its
images in a wx window.

- **sppasUndPlayer** stores the name of a file of an unsupported type and its
duration.

- **sppasMMPS** is a multi-media player: it manages a set of audio and video
players.

- **PlayerState** and **PlayerType** enumerate the states and the types of a
player.

- **MicrophoneStream** opens a recording stream with PyAudio, as a generator
of the audio chunks.


## Migration to the web

The display of the players is to be moved from wx to a page of swapp: a
window or a dialog, the page sending its requests with POST.

### Where wx is used

wx is not spread in the logic of the players. It is used by three mechanisms,
all of them in the main classes:

1. **The timer.** sppasBasePlayer inherits wx.Timer. Its method Notify()
displays the current image, with refresh_player_frame(), and sends EVT_TIMER
to the owner, which updates the displayed position. The timer requires the
event loop of wx.App.
2. **The events.** MediaEvents (from sppas.ui.wxapp.page_editor.media),
wx.PostEvent() and Bind() notify that a media is loaded or not.
sppasMMPS inherits wx.Object.
3. **The display.** sppasVideoPlayer creates and drives its window,
sppasImageFrame or VideoAnnotationFrame (from sppas.ui.wxapp.page_editor), in
its constructor, in _load() and in refresh_player_frame().

The other uses are marginal: wx.Platform for the delay to wait between two
frames, and wx.LogError(). The TestPanel classes at the end of the files are
wx only, and are not to be migrated.

What does not depend on wx: the reading of the media (sppasVideoReader,
audioopy), the playing of the sound (miniaudio, sounddevice, PyAudio), the
states, the period, seek(), tell(), the thread _play_process() and the
attribute _current_image. PlayerState, PlayerType and MicrophoneStream do not
use wx; sppasUndPlayer does not call wx, but it inherits sppasBasePlayer.

### The timer becomes the responsibility of the JavaScript

wx.Timer does not play the stream: the thread _play_process() does it, and it
stores the image to be displayed in _current_image. The timer is used only to
display that image at regular intervals, and to notify the owner.

In the web version, the JavaScript of the page does both: it asks with POST
for the current image and for the position given by tell(). The server then
needs no timer, and nothing is to be written in place of the inheritance of
wx.Timer, nor of the calls to Start(), Stop(), Notify() and
DeletePendingEvents().

Python has no periodic timer equivalent to wx.Timer: threading.Timer calls a
function once, in another thread; sched and asyncio run their calls in the
loop of the caller.

### Model, View and Controller

- **Model**: the reading of the media, the states, the period, seek(),
tell(), the thread _play_process() and _current_image.
- **Controller**: wx.Timer, which becomes the JavaScript of the page; and
MediaEvents with wx.PostEvent(), which become the answer to the POST.
- **View**: sppasImageFrame and VideoAnnotationFrame. The TestPanel classes
are both View and Controller.

Two remarks:

1. This split crosses the classes instead of separating them.
sppasBasePlayer is a wx.Timer: Model and Controller are in the same class.
sppasVideoPlayer creates and drives its window: Model and View are in the
same class. The migration is a reorganization of the four main classes,
sppasBasePlayer, the audio players, sppasVideoPlayer and sppasMMPS: the code
of the Model is moved out of them, and only its calls to wx change.
2. The playing of the sound does not need wx, but it is a rendering: it is on
the side of the View. The sound is played on the computer which runs Python:
this suits the local server, not the online one.
