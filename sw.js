async function ask(path, data = {}) {
  const response = await fetch(path, {method:'POST', headers:{'X-Study':'1','Content-Type':'application/json'}, body:JSON.stringify(data)});
  return response.json();
}
self.addEventListener('install', event => event.waitUntil(self.skipWaiting()));
self.addEventListener('activate', event => event.waitUntil(self.clients.claim()));
self.addEventListener('push', event => event.waitUntil((async () => {
  const show = (title, options) => self.registration.showNotification(title, options);
  let shot;
  try { shot = await ask('/pending'); }
  catch { return show('StudySnap is offline', {body:'Start the local helper again.'}); }
  if (!shot.id) return show('StudySnap connected', {body:'Chrome received the test push. No image was sent.'});
  return show('Explain this screenshot?', {
    body: shot.name + ' · Explain sends this crop to Gemini. Expires in 2 min.',
    data: {id:shot.id}, tag:'studysnap-crop',
    actions:[{action:'explain',title:'Explain'}, {action:'cancel',title:'Dismiss'}]
  });
})()));
self.addEventListener('notificationclick', event => {
  const id = event.notification.data?.id;
  event.notification.close();
  if (!id || !['explain',''].includes(event.action)) return;
  event.waitUntil((async () => {
    let text;
    try { text = (await ask('/explain', {id})).text; }
    catch { text = 'No response from the local helper.'; }
    await self.registration.showNotification('StudySnap', {body:text || 'Try a clearer crop.',tag:'studysnap-result'});
  })());
});
