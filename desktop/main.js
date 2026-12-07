// PIXBLEND Mapper, desktop shell (Electron). It loads the same index.html as the web version.
// Desktop gains: real output windows (drag them onto the projector screen) and WebSocket access to the local Spout/Syphon bridge.
const { app, BrowserWindow } = require('electron');
const path = require('path');

function createWindow() {
  const win = new BrowserWindow({
    width: 1600, height: 960, backgroundColor: '#18191b', title: 'PIXBLEND Mapper',
    webPreferences: { contextIsolation: true, sandbox: true }
  });
  // "New window" in Output opens a borderless black window the app draws into
  win.webContents.setWindowOpenHandler(() => ({
    action: 'allow',
    overrideBrowserWindowOptions: { backgroundColor: '#000000', autoHideMenuBar: true, title: 'PIXBLEND Mapper · Output' }
  }));
  win.loadFile(path.join(__dirname, 'index.html'));
}

app.whenReady().then(createWindow);
app.on('window-all-closed', () => { if (process.platform !== 'darwin') app.quit(); });
app.on('activate', () => { if (BrowserWindow.getAllWindows().length === 0) createWindow(); });
