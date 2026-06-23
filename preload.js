const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
  sendNotification: (title, body) => ipcRenderer.invoke('send-notification', { title, body }),
  updateTrayTooltip: (text) => ipcRenderer.invoke('update-tray-tooltip', text),
});