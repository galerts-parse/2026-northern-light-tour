// 2026 Northern Light Tour Application Script (Multi-Route & Google Maps Enabled)

let globalPayload = null;
let currentRouteKey = 'routeC'; // Default to Plan C (Max Abisko & Inari + Zero Heavy Loops)
let activeLeafletMap = null;

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', () => {
    initPasswordProtection();
  });
} else {
  initPasswordProtection();
}

function initPasswordProtection() {
  const authOverlay = document.getElementById('auth-overlay');
  const authModal = document.getElementById('auth-modal');
  const authForm = document.getElementById('auth-form');
  const pinInput = document.getElementById('pin-hidden-input');
  const boxes = document.querySelectorAll('.pin-digit-box');
  const authErrorMsg = document.getElementById('auth-error-msg');

  if (!authOverlay) return;

  const savedPin = sessionStorage.getItem('auth_pin');
  if (savedPin) {
    if (tryDecryptAndRender(savedPin)) {
      authOverlay.style.display = 'none';
      return;
    } else {
      sessionStorage.removeItem('auth_pin');
      sessionStorage.removeItem('auth_passed');
    }
  }

  if (pinInput) {
    setTimeout(() => {
      try { pinInput.focus(); } catch (e) {}
    }, 150);
  }

  function updateVisualBoxes() {
    if (!pinInput || !boxes.length) return;
    const val = pinInput.value.replace(/\D/g, '').slice(0, 4);
    pinInput.value = val;

    boxes.forEach((box, i) => {
      if (i < val.length) {
        box.textContent = '•';
        box.classList.add('filled');
        box.classList.remove('active');
      } else {
        box.textContent = '';
        box.classList.remove('filled');
        if (i === val.length) {
          box.classList.add('active');
        } else {
          box.classList.remove('active');
        }
      }
    });

    if (val.length === 4) {
      verifyPin();
    }
  }

  if (pinInput) {
    pinInput.addEventListener('input', updateVisualBoxes);
    pinInput.addEventListener('keyup', updateVisualBoxes);
  }

  if (authForm) {
    authForm.addEventListener('submit', (e) => {
      e.preventDefault();
      verifyPin();
    });
  }

  if (authModal) {
    authModal.addEventListener('click', () => {
      if (pinInput) pinInput.focus();
    });
  }

  function verifyPin() {
    if (!pinInput) return;
    const enteredPin = pinInput.value.trim();

    if (enteredPin.length < 4) return;

    if (tryDecryptAndRender(enteredPin)) {
      sessionStorage.setItem('auth_passed', 'true');
      sessionStorage.setItem('auth_pin', enteredPin);
      authOverlay.style.display = 'none';
      if (authErrorMsg) authErrorMsg.style.display = 'none';
    } else {
      if (authErrorMsg) authErrorMsg.style.display = 'block';
      if (authModal) {
        authModal.classList.add('shake');
        setTimeout(() => authModal.classList.remove('shake'), 500);
      }
      pinInput.value = '';
      updateVisualBoxes();
      try { pinInput.focus(); } catch (e) {}
    }
  }
}

function tryDecryptAndRender(pin) {
  if (typeof encryptedItineraryData === 'undefined' || typeof CryptoJS === 'undefined') return false;

  try {
    const bytes = CryptoJS.AES.decrypt(encryptedItineraryData, pin);
    const decryptedText = bytes.toString(CryptoJS.enc.Utf8);
    
    if (decryptedText && decryptedText.trim().startsWith('{')) {
      globalPayload = JSON.parse(decryptedText);

      setupRouteSelector();
      renderCurrentRoute();
      return true;
    }
  } catch (e) {
    console.error('Decryption failed:', e);
  }
  return false;
}

function setupRouteSelector() {
  const routeSelect = document.getElementById('route-selector');
  if (routeSelect && globalPayload && globalPayload.routes) {
    routeSelect.innerHTML = '';
    Object.keys(globalPayload.routes).forEach(key => {
      const r = globalPayload.routes[key];
      const opt = document.createElement('option');
      opt.value = key;
      opt.textContent = r.name;
      if (key === currentRouteKey) opt.selected = true;
      routeSelect.appendChild(opt);
    });

    routeSelect.addEventListener('change', (e) => {
      currentRouteKey = e.target.value;
      renderCurrentRoute();
    });
  }
}

function renderCurrentRoute() {
  if (!globalPayload || !globalPayload.routes) return;
  const activeRoute = globalPayload.routes[currentRouteKey] || globalPayload.routes['routeC'] || globalPayload.routes['routeB'];
  const itineraryData = activeRoute.days;

  if (document.getElementById('map')) {
    initItineraryMap(itineraryData);
  }
  if (document.getElementById('tour-package-content')) {
    renderTourPackageView(globalPayload, activeRoute);
  }
}

// Helper: Collect unbooked hotels, pending/modify requests, and unbooked tour slots for a route
function getUnbookedSummary(itineraryData) {
  const unbookedHotels = [];
  const pendingHotels = [];
  const modifyHotels = [];
  const unbookedTours = [];

  (itineraryData || []).forEach(d => {
    if (d.hotelStatus === 'unbooked') {
      unbookedHotels.push(d);
    } else if (d.hotelStatus === 'pending') {
      pendingHotels.push(d);
    } else if (d.hotelStatus === 'modify') {
      modifyHotels.push(d);
    }
    (d.ticketCosts || []).forEach(t => {
      if (t.booked === false) {
        unbookedTours.push({ day: d.day, date: d.date, location: d.location, item: t.item, cost: t.cost, url: t.url });
      }
    });
  });

  return { unbookedHotels, pendingHotels, modifyHotels, unbookedTours };
}

// Map & Itinerary Application Logic for index.html
function initItineraryMap(itineraryData) {
  const mapElem = document.getElementById('map');
  const listElem = document.getElementById('itinerary-list');

  if (!mapElem || typeof L === 'undefined' || !itineraryData) return;

  if (activeLeafletMap) {
    activeLeafletMap.remove();
    activeLeafletMap = null;
  }

  if (listElem) listElem.innerHTML = '';

  const map = L.map('map').setView([65.8252, 23.6886], 5);
  activeLeafletMap = map;

  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 18,
    attribution: '&copy; OpenStreetMap contributors'
  }).addTo(map);

  const { unbookedHotels, pendingHotels, modifyHotels, unbookedTours } = getUnbookedSummary(itineraryData);
  if (listElem && (unbookedHotels.length || pendingHotels.length || modifyHotels.length || unbookedTours.length)) {
    const summaryBox = document.createElement('div');
    summaryBox.style.cssText = 'background:#fffbeb; border:1px solid #fcd34d; border-radius:10px; padding:10px 12px; margin-bottom:10px; font-size:12px; color:#78350f;';
    const lines = [];
    if (unbookedHotels.length) {
      lines.push(`<div style="color:#991b1b;"><strong>⚠️ Hotels Not Booked (${unbookedHotels.length}):</strong> ${unbookedHotels.map(d => `Day ${d.day} ${d.location.split(',')[0]} (${d.date})`).join(', ')}</div>`);
    }
    if (pendingHotels.length) {
      lines.push(`<div style="margin-top:4px; color:#92400e;"><strong>⏳ Awaiting Host Approval:</strong> ${pendingHotels.map(d => `Day ${d.day} ${d.location.split(',')[0]} (${d.date})`).join(', ')}</div>`);
    }
    if (modifyHotels.length) {
      lines.push(`<div style="margin-top:4px; color:#92400e;"><strong>✏️ Change Sent (Awaiting Host):</strong> ${modifyHotels.map(d => `Day ${d.day} ${d.location.split(',')[0]} (${d.date})`).join(', ')}</div>`);
    }
    if (unbookedTours.length) {
      lines.push(`<div style="margin-top:4px; color:#9a3412;"><strong>🎟️ Slots Still To Book (${unbookedTours.length}):</strong> ${unbookedTours.map(t => `Day ${t.day}: ${t.item}`).join(' • ')}</div>`);
    }
    summaryBox.innerHTML = `<div style="font-weight:700; margin-bottom:4px;"><i class="fa-solid fa-bell"></i> Action Needed — Pending & Unbooked</div>${lines.join('')}`;
    listElem.appendChild(summaryBox);
  }

  const markers = [];
  const latLngs = [];

  itineraryData.forEach((day) => {
    latLngs.push(day.coords);

    const hasUnbookedTour = (day.ticketCosts || []).some(t => t.booked === false);
    let markerColor = '#2563eb';
    if (day.hotelStatus === 'confirmed') markerColor = '#16a34a';
    if (day.hotelStatus === 'modify' || day.hotelStatus === 'pending' || (day.hotelStatus === 'confirmed' && hasUnbookedTour)) markerColor = '#d97706';
    if (day.hotelStatus === 'unbooked') markerColor = '#dc2626';

    const customIcon = L.divIcon({
      className: 'custom-map-pin',
      html: `<div style="background-color:${markerColor}; color:white; font-weight:bold; width:28px; height:28px; border-radius:50%; display:flex; align-items:center; justify-content:center; border:2px solid white; box-shadow:0 2px 5px rgba(0,0,0,0.3); font-size:12px;">${day.day}</div>`,
      iconSize: [28, 28],
      iconAnchor: [14, 14]
    });

    const marker = L.marker(day.coords, { icon: customIcon }).addTo(map);
    
    const popupStatusBadge = day.hotelStatus === 'unbooked'
      ? '<span style="background:#fee2e2; color:#b91c1c; padding:2px 6px; border-radius:999px; font-size:10px; font-weight:700;">⚠️ HOTEL NOT BOOKED</span>'
      : day.hotelStatus === 'pending'
      ? '<span style="background:#fef3c7; color:#b45309; padding:2px 6px; border-radius:999px; font-size:10px; font-weight:700;">⏳ PENDING HOST</span>'
      : day.hotelStatus === 'modify'
      ? '<span style="background:#fef3c7; color:#b45309; padding:2px 6px; border-radius:999px; font-size:10px; font-weight:700;">✏️ CHANGE SENT</span>'
      : '<span style="background:#dcfce7; color:#15803d; padding:2px 6px; border-radius:999px; font-size:10px; font-weight:700;">✅ CONFIRMED</span>';

    const popupContent = `
      <div style="font-family:sans-serif; padding:5px;">
        <div style="margin-bottom:4px;">${popupStatusBadge}</div>
        <strong style="color:#0f172a; font-size:14px;">Day ${day.day} &bull; ${day.date}: ${day.title}</strong><br/>
        <span style="color:#64748b; font-size:12px;"><i class="fa-solid fa-location-dot"></i> ${day.location}</span><br/>
        <div style="margin-top:6px; font-size:12px;">
          <strong>Hotel:</strong> ${day.hotel}<br/>
          <strong>Ref:</strong> ${day.bookingRef}
        </div>
        <a href="${day.gmaps}" target="_blank" style="display:inline-block; margin-top:8px; background:#ea580c; color:white; padding:4px 8px; border-radius:4px; text-decoration:none; font-size:11px; font-weight:bold;"><i class="fa-solid fa-location-arrow"></i> Google Maps GPS</a>
      </div>
    `;
    marker.bindPopup(popupContent);
    markers.push(marker);

    if (listElem) {
      const item = document.createElement('div');
      let itemClass = 'day-item';
      if (day.hotelStatus === 'unbooked') itemClass += ' unbooked';
      else if (day.hotelStatus === 'modify' || day.hotelStatus === 'pending') itemClass += ' modify';
      else if (hasUnbookedTour) itemClass += ' tour-unbooked';
      item.className = itemClass;

      const pills = [];
      if (day.hotelStatus === 'unbooked') pills.push('<span class="status-pill unbooked">⚠️ Hotel Not Booked</span>');
      else if (day.hotelStatus === 'pending') pills.push('<span class="status-pill modify">⏳ Pending Host</span>');
      else if (day.hotelStatus === 'modify') pills.push('<span class="status-pill modify">✏️ Change Sent</span>');
      if (hasUnbookedTour) pills.push('<span class="status-pill tour">🎟️ Slot To Book</span>');

      item.innerHTML = `
        <div class="day-item-header">
          <span class="day-item-title">Day ${day.day}: ${day.location.split(',')[0]}</span>
          <span class="day-item-date">${day.date}</span>
        </div>
        <div class="day-item-sub">${day.title}</div>
        ${pills.length ? `<div style="display:flex; gap:4px; flex-wrap:wrap;">${pills.join('')}</div>` : ''}
      `;

      item.addEventListener('click', () => {
        document.querySelectorAll('.day-item').forEach(el => el.classList.remove('active'));
        item.classList.add('active');
        map.flyTo(day.coords, 8, { duration: 1.2 });
        marker.openPopup();
      });

      listElem.appendChild(item);
    }
  });

  const polyline = L.polyline(latLngs, {
    color: '#2563eb',
    weight: 4,
    opacity: 0.8,
    dashArray: '8, 8'
  }).addTo(map);

  map.fitBounds(polyline.getBounds(), { padding: [40, 40] });
}

// Render Tour Package View for tour_package.html
function renderTourPackageView(payload, activeRoute) {
  const container = document.getElementById('tour-package-content');
  const navContainer = document.getElementById('sidebar-nav-ul');
  if (!container || !activeRoute) return;

  const itineraryData = activeRoute.days;

  container.innerHTML = '';
  if (navContainer) navContainer.innerHTML = '';

  // 1. Sidebar Nav
  if (navContainer) {
    itineraryData.forEach(d => {
      const hasUnbookedTour = (d.ticketCosts || []).some(t => t.booked === false);
      const navBadge = d.hotelStatus === 'unbooked'
        ? ' <span style="color:#dc2626; font-weight:700;">⚠️</span>'
        : d.hotelStatus === 'pending'
        ? ' <span style="color:#d97706; font-weight:700;">⏳</span>'
        : d.hotelStatus === 'modify'
        ? ' <span style="color:#d97706; font-weight:700;">✏️</span>'
        : hasUnbookedTour
        ? ' <span style="color:#ea580c; font-weight:700;">🎟️</span>'
        : '';
      const li = document.createElement('li');
      li.innerHTML = `<a href="#day-${d.day}">Day ${d.day} &bull; ${d.date} &mdash; ${d.location.split(',')[0]}${navBadge}</a>`;
      navContainer.appendChild(li);
    });
    const extraLi1 = document.createElement('li');
    extraLi1.innerHTML = `<a href="#emergency-section" style="color: #dc2626; font-weight:600;"><i class="fa-solid fa-triangle-exclamation"></i> Emergency & Safety</a>`;
    navContainer.appendChild(extraLi1);
    const extraLi2 = document.createElement('li');
    extraLi2.innerHTML = `<a href="#packing-section" style="color: #16a34a; font-weight:600;"><i class="fa-solid fa-suitcase"></i> Packing Checklist</a>`;
    navContainer.appendChild(extraLi2);
  }

  // 1b. Unbooked / Pending Action Summary Card
  const { unbookedHotels, pendingHotels, modifyHotels, unbookedTours } = getUnbookedSummary(itineraryData);
  if (unbookedHotels.length || pendingHotels.length || modifyHotels.length || unbookedTours.length) {
    const actionCard = document.createElement('div');
    actionCard.className = 'day-card';
    actionCard.style.cssText = 'border-left: 5px solid #d97706; background: #fffdf7;';
    actionCard.innerHTML = `
      <h2 style="margin: 0 0 10px 0; color: #b45309; font-size: 1.15rem;">
        <i class="fa-solid fa-bell"></i> Action Tracker: Pending Confirmations & Unbooked Slots (${activeRoute.name.split(':')[0]})
      </h2>
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 12px;">
        ${unbookedHotels.length ? `
          <div style="background: #fef2f2; border: 1px solid #fca5a5; border-radius: 8px; padding: 12px;">
            <div style="font-weight: 700; color: #991b1b; margin-bottom: 6px;"><i class="fa-solid fa-bed"></i> Hotels Not Yet Booked</div>
            <ul style="margin: 0; padding-left: 18px; font-size: 0.86rem; color: #7f1d1d;">
              ${unbookedHotels.map(d => `<li style="margin-bottom: 4px;"><a href="#day-${d.day}" style="color:#991b1b; font-weight:700;">Day ${d.day} (${d.date}) — ${d.location}</a>: ${d.hotel}</li>`).join('')}
            </ul>
          </div>
        ` : ''}
        ${(pendingHotels.length || modifyHotels.length) ? `
          <div style="background: #fffbeb; border: 1px solid #fcd34d; border-radius: 8px; padding: 12px;">
            <div style="font-weight: 700; color: #b45309; margin-bottom: 6px;"><i class="fa-solid fa-hourglass-half"></i> Pending Host Approval / Changes</div>
            <ul style="margin: 0; padding-left: 18px; font-size: 0.86rem; color: #78350f;">
              ${pendingHotels.map(d => `<li style="margin-bottom: 4px;"><a href="#day-${d.day}" style="color:#b45309; font-weight:700;">Day ${d.day} (${d.date}) — ${d.location}</a>: ${d.bookingRef}</li>`).join('')}
              ${modifyHotels.map(d => `<li style="margin-bottom: 4px;"><a href="#day-${d.day}" style="color:#b45309; font-weight:700;">Day ${d.day} (${d.date}) — ${d.location}</a>: ${d.bookingRef}</li>`).join('')}
            </ul>
          </div>
        ` : ''}
        ${unbookedTours.length ? `
          <div style="background: #fff7ed; border: 1px solid #fdba74; border-radius: 8px; padding: 12px;">
            <div style="font-weight: 700; color: #c2410c; margin-bottom: 6px;"><i class="fa-solid fa-ticket"></i> Tour / Ticket Slots Still To Book</div>
            <ul style="margin: 0; padding-left: 18px; font-size: 0.86rem; color: #9a3412;">
              ${unbookedTours.map(t => `<li style="margin-bottom: 4px;"><a href="#day-${t.day}" style="color:#c2410c; font-weight:700;">Day ${t.day} (${t.date})</a>: ${t.item} (${t.cost}) ${t.url ? `<a href="${t.url}" target="_blank" style="color:#2563eb; font-weight:700; text-decoration:underline; margin-left:4px;">Open Link ↗</a>` : ''}</li>`).join('')}
            </ul>
          </div>
        ` : ''}
      </div>
      ${currentRouteKey === 'routeC' ? `
        <div style="margin-top: 10px; background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 6px; padding: 8px 12px; font-size: 0.84rem; color: #334155;">
          <strong>Confirmed & Paid Updates:</strong> ✅ Kiruna Huskies (Dec 16, 09:00–13:30) • ✅ Visit Abisko Snowmobile (Dec 18, 13:30) • ✅ Motel SEO Muonio (Dec 19–20) • ✅ Gold Digger's Timber Inari/Ivalo (Dec 20–22) • ✅ Lampivaara Amethyst Mine (Dec 22, €156). <strong>Remember to cancel:</strong> Kemi (Cozy Apartment by the Sea, Dec 19–21) + Sampo Icebreaker (if booked).
        </div>
      ` : ''}
    `;
    container.appendChild(actionCard);
  }

  // Helper: Detailed Booking & Confirmation Card Generator (Confidentiality Enforced)
  const getBookingInfoHtml = (dayNum, d) => {
    let accDetails = '';
    let transportDetails = '';

    // 1. Rental Car details ONLY for Day 1 (Pick-up) and Day 14 (Drop-off)
    if (dayNum === 1) {
      transportDetails = `
        <div style="background: #ffffff; border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px; margin-top: 8px;">
          <div style="font-weight: 700; color: #0369a1; font-size: 0.85rem; display: flex; justify-content: space-between; align-items: center;">
            <span><i class="fa-solid fa-car"></i> Car Rental Pick-up: Enterprise Rent-A-Car</span>
            <span class="badge-tag confirmed">✅ Pick-up Day</span>
          </div>
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 6px; margin-top: 6px; font-size: 0.82rem; color: #334155;">
            <div><strong>Booking Agency:</strong> Enterprise Rent-A-Car</div>
            <div><strong>Vehicle Class:</strong> VW Golf or Similar (Automatic)</div>
            <div><strong>Pick-up Location:</strong> Rovaniemi Airport (Sat Dec 12 @ 5:00 PM)</div>
            <div><strong>Return Location:</strong> Rovaniemi Airport (Fri Dec 25 @ 8:30 PM)</div>
            <div><strong>Coverage:</strong> Unlimited km, Zero Excess, CDW, RAP</div>
          </div>
        </div>
      `;
    } else if (dayNum === 14) {
      transportDetails = `
        <div style="background: #ffffff; border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px; margin-top: 8px;">
          <div style="font-weight: 700; color: #0369a1; font-size: 0.85rem; display: flex; justify-content: space-between; align-items: center;">
            <span><i class="fa-solid fa-car"></i> Car Rental Return / Drop-off: Enterprise Rent-A-Car</span>
            <span class="badge-tag confirmed">✅ Drop-off Day</span>
          </div>
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 6px; margin-top: 6px; font-size: 0.82rem; color: #334155;">
            <div><strong>Booking Agency:</strong> Enterprise Rent-A-Car</div>
            <div><strong>Drop-off Location:</strong> Rovaniemi Airport (Fri Dec 25 @ 8:30 PM)</div>
            <div><strong>Vehicle Class:</strong> VW Golf or Similar (Automatic)</div>
          </div>
        </div>
      `;
    }

    // 2. Specific accommodation details per day (Use customBookingCard if supplied by route, e.g. Plan C)
    if (d.customBookingCard) {
      const cb = d.customBookingCard;
      const isUnbooked = cb.status === 'unbooked';
      const isPendingOrModify = cb.status === 'modify' || cb.status === 'pending';
      const boxBg = isUnbooked ? '#fef2f2' : isPendingOrModify ? '#fffbeb' : '#ffffff';
      const boxBorder = isUnbooked ? '#fca5a5' : isPendingOrModify ? '#fcd34d' : '#cbd5e1';
      const titleColor = isUnbooked ? '#b91c1c' : isPendingOrModify ? '#b45309' : '#15803d';
      const badgeCls = isUnbooked ? 'unbooked' : isPendingOrModify ? 'modify' : 'confirmed';
      accDetails = `
        <div style="background: ${boxBg}; border: 1px solid ${boxBorder}; border-radius: 6px; padding: 10px; margin-top: 6px;">
          <div style="font-weight: 700; color: ${titleColor}; font-size: 0.85rem; display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap;">
            <span><i class="fa-solid fa-house-chimney"></i> ${cb.name}</span>
            <span class="badge-tag ${badgeCls}">${cb.badge}</span>
          </div>
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 6px; margin-top: 6px; font-size: 0.82rem; color: #334155;">
            <div><strong>Booking Agency:</strong> ${cb.agency}</div>
            <div><strong>Stay Dates:</strong> ${cb.dates}</div>
            <div><strong>Address / Location:</strong> ${cb.address}</div>
          </div>
          ${cb.action ? `<div style="margin-top: 8px; padding: 6px 8px; border-radius: 4px; background: rgba(255,255,255,0.8); font-size: 0.81rem; color: ${titleColor}; font-weight: 600;"><i class="fa-solid fa-bell"></i> Action: ${cb.action}</div>` : ''}
        </div>
      `;
    } else if (dayNum === 1) {
      accDetails = `
        <div style="background: #ffffff; border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px; margin-top: 6px;">
          <div style="font-weight: 700; color: #15803d; font-size: 0.85rem; display: flex; justify-content: space-between; align-items: center;">
            <span><i class="fa-solid fa-house-chimney"></i> Home in Rovaniemi</span>
            <span class="badge-tag confirmed">✅ Confirmed</span>
          </div>
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 6px; margin-top: 6px; font-size: 0.82rem; color: #334155;">
            <div><strong>Booking Agency:</strong> Airbnb</div>
            <div><strong>Stay Duration:</strong> 1 Night (Check-in Sat Dec 12, Check-out Sun Dec 13)</div>
            <div><strong>Check-in:</strong> Sat, Dec 12 @ 3:00 PM</div>
            <div><strong>Check-out:</strong> Sun, Dec 13 @ 12:00 PM</div>
            <div><strong>Address / Location:</strong> Central Rovaniemi, Lapland, Finland</div>
          </div>
        </div>
      `;
    } else if (dayNum === 2 || dayNum === 3) {
      accDetails = `
        <div style="background: #ffffff; border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px; margin-top: 6px;">
          <div style="font-weight: 700; color: #15803d; font-size: 0.85rem; display: flex; justify-content: space-between; align-items: center;">
            <span><i class="fa-solid fa-house-chimney"></i> Stuga i Storklinten</span>
            <span class="badge-tag confirmed">✅ Confirmed</span>
          </div>
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 6px; margin-top: 6px; font-size: 0.82rem; color: #334155;">
            <div><strong>Booking Agency:</strong> Booking.com</div>
            <div><strong>Stay Duration:</strong> 2 Nights (Check-in Dec 13, Check-out Dec 15)</div>
            <div><strong>Check-in Window:</strong> Sun, Dec 13 (00:00 – 23:59)</div>
            <div><strong>Check-out Time:</strong> Tue, Dec 15 (until 12:00)</div>
            <div><strong>Address / Location:</strong> Storklinten Ski Resort, Boden, Sweden</div>
          </div>
        </div>
      `;
    } else if (dayNum === 4) {
      accDetails = `
        <div style="background: #ffffff; border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px; margin-top: 6px;">
          <div style="font-weight: 700; color: #15803d; font-size: 0.85rem; display: flex; justify-content: space-between; align-items: center;">
            <span><i class="fa-solid fa-house-chimney"></i> Northernlight Cabin</span>
            <span class="badge-tag confirmed">✅ Confirmed</span>
          </div>
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 6px; margin-top: 6px; font-size: 0.82rem; color: #334155;">
            <div><strong>Booking Agency:</strong> Booking.com</div>
            <div><strong>Stay Duration:</strong> 1 Night (Dec 15 – Dec 16)</div>
            <div><strong>Check-in Window:</strong> Tue, Dec 15 (15:00 – 23:59)</div>
            <div><strong>Check-out Time:</strong> Wed, Dec 16 (until 12:00)</div>
            <div><strong>Address / Location:</strong> Kiruna, Sweden</div>
          </div>
        </div>
      `;
    } else if (dayNum >= 5 && dayNum <= 7) {
      accDetails = `
        <div style="background: #ffffff; border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px; margin-top: 6px;">
          <div style="font-weight: 700; color: #15803d; font-size: 0.85rem; display: flex; justify-content: space-between; align-items: center;">
            <span><i class="fa-solid fa-building-user"></i> Aurora View Apt – Walk to Train & Ski</span>
            <span class="badge-tag confirmed">✅ Confirmed</span>
          </div>
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 6px; margin-top: 6px; font-size: 0.82rem; color: #334155;">
            <div><strong>Booking Agency:</strong> Airbnb</div>
            <div><strong>Address:</strong> GAMMELGÅRDSVÄGEN 10 Lgh, Kiruna V 981 93, Sweden</div>
            <div><strong>Check-in:</strong> Wed, Dec 16 @ 3:00 PM</div>
            <div><strong>Check-out:</strong> Sat, Dec 19 @ 12:00 PM</div>
            <div><strong>Stay Duration:</strong> 3 Nights</div>
          </div>
        </div>
      `;
    } else if (dayNum === 8 || dayNum === 9) {
      accDetails = `
        <div style="background: #ffffff; border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px; margin-top: 6px;">
          <div style="font-weight: 700; color: #15803d; font-size: 0.85rem; display: flex; justify-content: space-between; align-items: center;">
            <span><i class="fa-solid fa-building"></i> Cozy Apartment by the Sea</span>
            <span class="badge-tag confirmed">✅ Confirmed</span>
          </div>
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 6px; margin-top: 6px; font-size: 0.82rem; color: #334155;">
            <div><strong>Booking Agency:</strong> Booking.com</div>
            <div><strong>Stay Duration:</strong> 2 Nights (Check-in Dec 19, Check-out Dec 21)</div>
            <div><strong>Check-in Window:</strong> Sat, Dec 19 (00:00 – 23:59)</div>
            <div><strong>Check-out Time:</strong> Mon, Dec 21 (11:00 – 12:00)</div>
            <div><strong>Address / Location:</strong> Kemi, Lapland, Finland</div>
          </div>
        </div>
      `;
    } else if (dayNum === 10 || dayNum === 11) {
      accDetails = `
        <div style="background: #ffffff; border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px; margin-top: 6px;">
          <div style="font-weight: 700; color: #15803d; font-size: 0.85rem; display: flex; justify-content: space-between; align-items: center;">
            <span><i class="fa-solid fa-house-chimney-window"></i> Idyllic Sauna Cottage by the Lake</span>
            <span class="badge-tag confirmed">✅ Confirmed</span>
          </div>
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 6px; margin-top: 6px; font-size: 0.82rem; color: #334155;">
            <div><strong>Booking Agency:</strong> Airbnb</div>
            <div><strong>Address:</strong> Rantapolku 1, Posio, Lappi 97900, Finland</div>
            <div><strong>Check-in:</strong> Mon, Dec 21 @ 3:00 PM</div>
            <div><strong>Check-out:</strong> Wed, Dec 23 @ 11:00 AM</div>
            <div><strong>Stay Duration:</strong> 2 Nights</div>
          </div>
        </div>
      `;
    } else if (dayNum === 12) {
      accDetails = `
        <div style="background: #ffffff; border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px; margin-top: 6px;">
          <div style="font-weight: 700; color: #15803d; font-size: 0.85rem; display: flex; justify-content: space-between; align-items: center;">
            <span><i class="fa-solid fa-house-chimney-window"></i> Hakamajat Cottages</span>
            <span class="badge-tag confirmed">✅ Confirmed</span>
          </div>
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 6px; margin-top: 6px; font-size: 0.82rem; color: #334155;">
            <div><strong>Booking Agency:</strong> Booking.com</div>
            <div><strong>Address:</strong> 18 Karsikkolammentie, 93280 Syöte, Finland</div>
            <div><strong>Hotel Phone:</strong> +358 40 5057096</div>
            <div><strong>Check-in:</strong> Wed, Dec 23 @ 16:00 – 22:00</div>
            <div><strong>Check-out:</strong> Thu, Dec 24 @ 07:00 – 12:00</div>
            <div><strong>Stay Duration:</strong> 1 Night (One-Bedroom Chalet)</div>
          </div>
        </div>
      `;
    } else if (dayNum === 13) {
      accDetails = `
        <div style="background: #ffffff; border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px; margin-top: 6px;">
          <div style="font-weight: 700; color: #15803d; font-size: 0.85rem; display: flex; justify-content: space-between; align-items: center;">
            <span><i class="fa-solid fa-igloo"></i> Syöte Igloos / Iso-Syöte Glass Igloo</span>
            <span class="badge-tag confirmed">✅ Confirmed</span>
          </div>
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 6px; margin-top: 6px; font-size: 0.82rem; color: #334155;">
            <div><strong>Booking Agency:</strong> Booking.com</div>
            <div><strong>Stay Duration:</strong> 1 Night (Dec 24 – Dec 25)</div>
            <div><strong>Check-in Window:</strong> Thu, Dec 24 (15:00 – 23:59)</div>
            <div><strong>Check-out Time:</strong> Fri, Dec 25 (06:00 – 12:00)</div>
            <div><strong>Address / Location:</strong> Iso-Syöte, Pudasjärvi, Finland</div>
          </div>
        </div>
      `;
    } else if (dayNum === 14) {
      accDetails = `
        <div style="background: #ffffff; border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px; margin-top: 6px;">
          <div style="font-weight: 700; color: #15803d; font-size: 0.85rem; display: flex; justify-content: space-between; align-items: center;">
            <span><i class="fa-solid fa-train"></i> VR Santa Claus Express Overnight Sleeper Train</span>
            <span class="badge-tag confirmed">✅ Confirmed</span>
          </div>
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 6px; margin-top: 6px; font-size: 0.82rem; color: #334155;">
            <div><strong>Booking Agency:</strong> VR Finland</div>
            <div><strong>Train Route:</strong> Night Train 274 (Rovaniemi → Helsinki)</div>
            <div><strong>Departure:</strong> Fri, Dec 25 @ 21:00 (Rovaniemi Railway Station)</div>
            <div><strong>Arrival:</strong> Sat, Dec 26 @ 09:15 AM (Helsinki Central Station)</div>
            <div><strong>Cabin Type:</strong> Private Sleeper Cabin for 2 people</div>
          </div>
        </div>
      `;
    } else if (dayNum === 15) {
      accDetails = `
        <div style="background: #ffffff; border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px; margin-top: 6px;">
          <div style="font-weight: 700; color: #15803d; font-size: 0.85rem; display: flex; justify-content: space-between; align-items: center;">
            <span><i class="fa-solid fa-hotel"></i> Scandic Grand Central Helsinki</span>
            <span class="badge-tag confirmed">✅ Confirmed</span>
          </div>
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 6px; margin-top: 6px; font-size: 0.82rem; color: #334155;">
            <div><strong>Booking Agency:</strong> Booking.com</div>
            <div><strong>Address:</strong> 13 Vilhonkatu, Kluuvi, 00100 Helsinki, Finland</div>
            <div><strong>Hotel Phone:</strong> +358 300 308401</div>
            <div><strong>Check-in:</strong> Sat, Dec 26 @ 16:00</div>
            <div><strong>Check-out:</strong> Sun, Dec 27 @ 12:00 PM</div>
          </div>
        </div>
      `;
    } else if (dayNum === 16) {
      accDetails = `
        <div style="background: #ffffff; border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px; margin-top: 6px;">
          <div style="font-weight: 700; color: #15803d; font-size: 0.85rem; display: flex; justify-content: space-between; align-items: center;">
            <span><i class="fa-solid fa-building-user"></i> Tallinn City Apartments - Town Hall Square</span>
            <span class="badge-tag confirmed">✅ Confirmed</span>
          </div>
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 6px; margin-top: 6px; font-size: 0.82rem; color: #334155;">
            <div><strong>Booking Agency:</strong> Booking.com</div>
            <div><strong>Address:</strong> Kullasepa Street 11, Tallinn City-Centre, 10132 Tallinn, Estonia</div>
            <div><strong>Hotel Phone:</strong> +372 525 5321</div>
            <div><strong>Check-in:</strong> Sun, Dec 27 @ 16:00</div>
            <div><strong>Check-out:</strong> Mon, Dec 28 @ 12:00 PM</div>
          </div>
        </div>
      `;
    } else if (dayNum === 17) {
      accDetails = `
        <div style="background: #ffffff; border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px; margin-top: 6px;">
          <div style="font-weight: 700; color: #15803d; font-size: 0.85rem; display: flex; justify-content: space-between; align-items: center;">
            <span><i class="fa-solid fa-ship"></i> Tallink Silja M/S Baltic Queen Overnight Baltic Cruise</span>
            <span class="badge-tag confirmed">✅ Confirmed</span>
          </div>
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 6px; margin-top: 6px; font-size: 0.82rem; color: #334155;">
            <div><strong>Booking Agency:</strong> Tallink Silja Line</div>
            <div><strong>Vessel Name:</strong> M/S Baltic Queen</div>
            <div><strong>Route:</strong> Tallinn D-Terminal → Stockholm Värtahamnen</div>
            <div><strong>Departure:</strong> Mon, Dec 28 @ 18:00 (Check-in 17:00 at D-Terminal)</div>
            <div><strong>Arrival:</strong> Tue, Dec 29 @ 10:30 AM (Stockholm Värtahamnen)</div>
            <div><strong>Cabin Type:</strong> Private Sea-View Cabin</div>
          </div>
        </div>
      `;
    } else if (dayNum === 18 || dayNum === 19) {
      accDetails = `
        <div style="background: #ffffff; border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px; margin-top: 6px;">
          <div style="font-weight: 700; color: #15803d; font-size: 0.85rem; display: flex; justify-content: space-between; align-items: center;">
            <span><i class="fa-solid fa-hotel"></i> Sheraton Stockholm Hotel</span>
            <span class="badge-tag confirmed">✅ Confirmed</span>
          </div>
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 6px; margin-top: 6px; font-size: 0.82rem; color: #334155;">
            <div><strong>Booking Agency:</strong> Marriott Bonvoy Points</div>
            <div><strong>Address:</strong> Tegelbacken 6, 101 23 Stockholm, Sweden</div>
            <div><strong>Hotel Phone:</strong> +46-8-4123400</div>
            <div><strong>Stay Duration:</strong> 2 Nights (Check-in Tue Dec 29 @ 16:00, Check-out Thu Dec 31 @ 12:00)</div>
            <div><strong>Room Type:</strong> Classic Guest Room (1 King Bed)</div>
          </div>
        </div>
      `;
    } else if (dayNum === 20 || dayNum === 21) {
      const sjRemark = dayNum === 20 ? `
        <div style="background: #fef3c7; border: 1px solid #fcd34d; border-radius: 6px; padding: 8px; margin-top: 6px; font-size: 0.82rem; color: #92400e;">
          <strong>📌 BOOK LATER REMINDER:</strong> SJ High-Speed Train tickets for Dec 31 (Stockholm → Copenhagen) release ~90 days in advance in <strong>late September / early October 2026</strong>. Set an alert on <a href="https://www.sj.se/en" target="_blank" style="color: #b45309; font-weight:700;">SJ.se</a> or <a href="https://www.omio.com" target="_blank" style="color: #b45309; font-weight:700;">Omio.com</a>!
        </div>
      ` : '';

      accDetails = `
        <div style="background: #ffffff; border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px; margin-top: 6px;">
          <div style="font-weight: 700; color: #15803d; font-size: 0.85rem; display: flex; justify-content: space-between; align-items: center;">
            <span><i class="fa-solid fa-hotel"></i> Four Points Flex by Sheraton Copenhagen City</span>
            <span class="badge-tag confirmed">✅ Confirmed</span>
          </div>
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 6px; margin-top: 6px; font-size: 0.82rem; color: #334155;">
            <div><strong>Booking Agency:</strong> Marriott Bonvoy Points</div>
            <div><strong>Address:</strong> Helgolandsgade 14, 1653 Copenhagen, Denmark</div>
            <div><strong>Hotel Phone:</strong> +45 20353888</div>
            <div><strong>Stay Duration:</strong> 2 Nights (Check-in Thu Dec 31 @ 14:00, Check-out Sat Jan 02 @ 11:00)</div>
            <div><strong>Room Type:</strong> Efficient Double Room (1 Double Bed)</div>
          </div>
          ${sjRemark}
        </div>
      `;
    } else if (dayNum === 22) {
      accDetails = `
        <div style="background: #ffffff; border: 1px solid #cbd5e1; border-radius: 6px; padding: 10px; margin-top: 6px;">
          <div style="font-weight: 700; color: #15803d; font-size: 0.85rem; display: flex; justify-content: space-between; align-items: center;">
            <span><i class="fa-solid fa-plane"></i> Flight Home: Singapore Airlines SQ352 Non-stop</span>
            <span class="badge-tag confirmed">✅ Confirmed Flight</span>
          </div>
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 6px; margin-top: 6px; font-size: 0.82rem; color: #334155;">
            <div><strong>Booking Agency:</strong> Singapore Airlines</div>
            <div><strong>Flight Number:</strong> SQ352 (Non-stop)</div>
            <div><strong>Departure:</strong> CPH Terminal 3 @ Sat, Jan 02 @ 12:00 PM</div>
            <div><strong>Arrival:</strong> SIN Changi @ Sun, Jan 03 @ 07:30 AM</div>
          </div>
        </div>
      `;
    }

    const hotelLinksHtml = (d.hotelLinks || []).map(hl => `
      <a href="${hl.url}" target="_blank" class="action-btn blue" style="font-size: 11px; padding: 3px 8px; margin-right: 4px;"><i class="fa-solid fa-arrow-up-right-from-square"></i> Book ${hl.name}</a>
      ${hl.gmaps ? `<a href="${hl.gmaps}" target="_blank" class="action-btn orange" style="font-size: 11px; padding: 3px 8px;"><i class="fa-solid fa-location-arrow"></i> Hotel GPS</a>` : ''}
    `).join(' ');

    const decisionBookmarkHtml = d.decisionBookmark ? `
      <div class="info-block" style="background: #eff6ff; border: 1px solid #93c5fd; margin-bottom: 15px; display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap;">
        <div style="font-size: 0.85rem; color: #1e3a8a;">
          <div style="font-weight: 700; margin-bottom: 3px;"><i class="fa-solid fa-bookmark" style="color: #2563eb;"></i> ${d.decisionBookmark.title}</div>
          <div style="color: #334155;">${d.decisionBookmark.note}</div>
        </div>
        <a href="${d.decisionBookmark.url}" target="_blank" class="action-btn blue" style="font-size: 11px; padding: 6px 12px; flex-shrink: 0; white-space: nowrap;"><i class="fa-solid fa-arrow-up-right-from-square"></i> Revisit STF Sky Station</a>
      </div>
    ` : '';

    return `
      <div class="info-block" style="background: #f8fafc; border: 1px solid #cbd5e1; box-shadow: 0 1px 3px rgba(0,0,0,0.05); margin-bottom: 15px;">
        <div class="info-block-title" style="color: #1e293b; font-size: 0.92rem; border-bottom: 1px solid #e2e8f0; padding-bottom: 6px; display: flex; justify-content: space-between; align-items: center;">
          <span><i class="fa-solid fa-file-invoice" style="color: #2563eb;"></i> 📋 Reserved Booking Details & Confirmation References:</span>
          ${hotelLinksHtml ? `<div>${hotelLinksHtml}</div>` : ''}
        </div>
        ${accDetails}
        ${transportDetails}
      </div>
      ${decisionBookmarkHtml}
    `;
  };

  // 2. Day Cards
  itineraryData.forEach((d) => {
    const statusCls = d.hotelStatus;
    const statusLabel = statusCls === 'confirmed' ? '✅ Confirmed' : '📌 Booking Pending';
    const tagsHtml = (d.tags || []).map(t => `<span class="chip">#${t}</span>`).join('');
    const bookingBlockHtml = getBookingInfoHtml(d.day, d);

    // Hourly schedule with Google Maps links
    const hourlyHtml = (d.hourlySchedule || []).map(h => `
      <div style="display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 8px; font-size: 0.88rem; border-bottom: 1px dashed #e2e8f0; padding-bottom: 4px;">
        <div>
          <span style="font-weight: 700; color: #2563eb; width: 100px; display: inline-block;">${h.time}</span>
          <span style="color: #334155;">${h.activity}</span>
        </div>
        ${h.gmaps ? `<a href="${h.gmaps}" target="_blank" class="action-btn orange" style="font-size: 10px; padding: 2px 6px; flex-shrink: 0;"><i class="fa-solid fa-location-arrow"></i> GPS</a>` : ''}
      </div>
    `).join('');

    // Food Guide Button Block (Deep Link to FOOD! Guide)
    const foodHtml = `
      <div class="info-block" style="background: #fff7ed; border: 1px solid #fed7aa; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; padding: 12px 16px;">
        <div style="color: #c2410c; font-weight: 600; font-size: 0.9rem;">
          <i class="fa-solid fa-utensils" style="margin-right: 6px;"></i> <strong>Day ${d.day} (${d.date}) Dining Guide:</strong> Comfort Eats, Upscale & Fine Dining options available on the FOOD! page.
        </div>
        <a href="food.html#day-${d.day}" class="action-btn orange" style="font-size: 12px; padding: 6px 14px; text-decoration: none; font-weight: 700; flex-shrink: 0; box-shadow: 0 1px 3px rgba(234,88,12,0.2);">
          <i class="fa-solid fa-utensils"></i> Open Day ${d.day} FOOD! Options &rarr;
        </a>
      </div>
    `;


    // Hotel links & Maps
    const hotelLinksHtml = (d.hotelLinks || []).map(hl => `
      <a href="${hl.url}" target="_blank" class="action-btn blue" style="font-size: 11px; padding: 3px 8px; margin-right: 4px;"><i class="fa-solid fa-arrow-up-right-from-square"></i> Book ${hl.name}</a>
      ${hl.gmaps ? `<a href="${hl.gmaps}" target="_blank" class="action-btn orange" style="font-size: 11px; padding: 3px 8px;"><i class="fa-solid fa-location-arrow"></i> Hotel GPS</a>` : ''}
    `).join(' ');

    // Tickets & Costs
    const ticketsHtml = (d.ticketCosts || []).map(t => {
      const isUnbooked = t.booked === false;
      const isPaid = t.booked === true;
      const rowStyle = isUnbooked
        ? 'display: flex; justify-content: space-between; align-items: center; background: #fef2f2; padding: 8px 12px; border-radius: 6px; margin-bottom: 6px; font-size: 0.85rem; border: 1px solid #fca5a5; gap: 8px; flex-wrap: wrap;'
        : isPaid
        ? 'display: flex; justify-content: space-between; align-items: center; background: #f0fdf4; padding: 8px 12px; border-radius: 6px; margin-bottom: 6px; font-size: 0.85rem; border: 1px solid #86efac; gap: 8px; flex-wrap: wrap;'
        : 'display: flex; justify-content: space-between; align-items: center; background: white; padding: 8px 12px; border-radius: 6px; margin-bottom: 6px; font-size: 0.85rem; border: 1px solid #e2e8f0; gap: 8px; flex-wrap: wrap;';
      const statusBadge = isUnbooked
        ? '<span class="badge-tag unbooked" style="font-size: 0.72rem; padding: 2px 7px;">⚠️ Not Booked</span>'
        : isPaid
        ? '<span class="badge-tag confirmed" style="font-size: 0.72rem; padding: 2px 7px;">✅ Confirmed & Paid</span>'
        : '';
      return `
        <div style="${rowStyle}">
          <span><strong>${t.item}</strong> (${t.cost}) ${statusBadge}</span>
          <a href="${t.url}" target="_blank" class="action-btn ${isUnbooked ? 'orange' : 'green'}" style="font-size: 11px; padding: 3px 8px;"><i class="fa-solid fa-ticket"></i> ${isUnbooked ? 'Book Slot' : isPaid ? 'Provider Site' : 'Buy Ticket'}</a>
        </div>
      `;
    }).join('');

    // Aurora Spots with GPS
    const auroraHtml = (d.auroraSpots || []).map(a => `
      <div style="background: #0f172a; color: #f8fafc; padding: 10px 14px; border-radius: 8px; margin-top: 10px; font-size: 0.85rem; display: flex; justify-content: space-between; align-items: center;">
        <div>
          <span style="color: #38bdf8; font-weight: 700;"><i class="fa-solid fa-meteor"></i> Self-Drive Aurora Spot: ${a.name}</span><br/>
          <span style="color: #cbd5e1;">${a.desc}</span>
        </div>
        <a href="${a.gmaps}" target="_blank" class="action-btn orange" style="font-size: 11px; padding: 4px 8px; flex-shrink: 0;"><i class="fa-solid fa-location-arrow"></i> Aurora GPS</a>
      </div>
    `).join('');

    // Outdoor Trails & Terrain Details
    const trailsHtml = (d.trails || []).map(tr => `
      <div style="background: #f0fdf4; border: 1px solid #bbf7d0; padding: 12px; border-radius: 8px; margin-top: 10px;">
        <div style="font-weight: 700; color: #15803d; font-size: 0.9rem; display: flex; justify-content: space-between; align-items: center;">
          <span><i class="fa-solid fa-person-hiking"></i> Outdoor Trail: ${tr.name}</span>
          ${tr.parkUrl ? `<a href="${tr.parkUrl}" target="_blank" class="action-btn green" style="font-size: 10px; padding: 2px 6px;"><i class="fa-solid fa-tree"></i> ${tr.parkName || 'Park Site'}</a>` : ''}
        </div>
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 8px; margin-top: 8px; font-size: 0.82rem; color: #334155;">
          <div><strong>Walk Distance:</strong> ${tr.distance}</div>
          <div><strong>Duration:</strong> ${tr.duration}</div>
          ${tr.elevation ? `<div><strong>Elevation Profile:</strong> ${tr.elevation}</div>` : ''}
        </div>
        <div style="margin-top: 6px; font-size: 0.82rem; color: #475569; border-top: 1px dashed #cbd5e1; padding-top: 6px;">
          <strong>Terrain & Gear:</strong> ${tr.terrain}
        </div>
        ${tr.trailheadGmaps ? `<a href="${tr.trailheadGmaps}" target="_blank" class="action-btn orange" style="font-size: 10px; padding: 2px 6px; margin-top: 6px; display: inline-flex;"><i class="fa-solid fa-location-arrow"></i> Trailhead / Parking GPS</a>` : ''}
      </div>
    `).join('');

    // Supermarket info block
    let supermarketHtml = '';
    if (d.supermarket && d.supermarket.name) {
      const sm = d.supermarket;
      supermarketHtml = `
        <div class="info-block" style="background: #f0fdf4; border: 1px solid #bbf7d0; margin-bottom: 15px;">
          <div class="info-block-title" style="color: #15803d; font-size: 0.88rem; display: flex; justify-content: space-between; align-items: center;">
            <span><i class="fa-solid fa-cart-shopping"></i> 🛒 Nearest Local Supermarket & Grocery Store:</span>
            ${sm.gmaps ? `<a href="${sm.gmaps}" target="_blank" class="action-btn orange" style="font-size: 10px; padding: 2px 6px;"><i class="fa-solid fa-location-arrow"></i> Supermarket GPS</a>` : ''}
          </div>
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 6px; margin-top: 6px; font-size: 0.82rem; color: #1e293b;">
            <div><strong>Store:</strong> ${sm.name}</div>
            <div><strong>Location:</strong> ${sm.address}</div>
            <div style="grid-column: 1 / -1; color: #166534; background: #dcfce7; padding: 4px 8px; border-radius: 4px;"><strong>Operating Hours on Date:</strong> ${sm.hours}</div>
          </div>
        </div>
      `;
    }

    const card = document.createElement('div');
    card.id = `day-${d.day}`;
    card.className = 'day-card';
    if (d.hotelStatus === 'unbooked') {
      card.style.borderLeft = '5px solid #dc2626';
    } else if (d.hotelStatus === 'modify' || d.hotelStatus === 'pending') {
      card.style.borderLeft = '5px solid #d97706';
    }
    card.innerHTML = `
      <div class="day-header">
        <div>
          <span style="color: #2563eb; font-weight: 700; font-size: 0.9rem;">DAY ${d.day} &bull; ${d.date}</span>
          <div class="day-title">${d.title}</div>
        </div>
        <div class="day-meta">
          <span><i class="fa-solid fa-location-dot"></i> ${d.location}</span>
          <span><i class="fa-solid fa-car"></i> ${d.distance}</span>
          <a href="food.html#day-${d.day}" class="action-btn blue" style="font-size: 11px; padding: 3px 8px;"><i class="fa-solid fa-utensils"></i> 🍽️ Food Options</a>
          <a href="${d.gmaps}" target="_blank" class="action-btn orange" style="font-size: 11px; padding: 3px 8px;"><i class="fa-solid fa-location-arrow"></i> Day GPS</a>
        </div>
      </div>

      ${bookingBlockHtml}
      ${supermarketHtml}

      <div style="margin-bottom: 15px; color: #334155; font-size: 0.95rem;">
        <strong><i class="fa-solid fa-compass" style="color: #2563eb; margin-right: 6px;"></i>Key Highlights:</strong><br/>
        ${d.activities}
      </div>

      <div class="info-block" style="background: #f8fafc;">
        <div class="info-block-title"><i class="fa-solid fa-clock" style="color: #2563eb;"></i> Hourly Schedule Breakdown:</div>
        ${hourlyHtml}
      </div>

      ${trailsHtml}

      ${foodHtml}

      ${ticketsHtml ? `
        <div class="info-block" style="background: #f0fdf4;">
          <div class="info-block-title"><i class="fa-solid fa-ticket" style="color: #16a34a;"></i> Required Tickets & Booking Links:</div>
          ${ticketsHtml}
        </div>
      ` : ''}

      ${auroraHtml}

      <div class="tag-list" style="margin-top: 15px;">
        ${tagsHtml}
      </div>
    `;
    container.appendChild(card);
  });

  // 3. Emergency & Safety Section
  if (payload.emergencyGuide) {
    const eg = payload.emergencyGuide;
    const emergencyCard = document.createElement('div');
    emergencyCard.id = 'emergency-section';
    emergencyCard.className = 'day-card';
    emergencyCard.style.borderLeft = '4px solid #dc2626';
    emergencyCard.innerHTML = `
      <h2 style="margin-top:0; color: #dc2626;"><i class="fa-solid fa-shield-halved"></i> Emergency Contacts & Winter Driving Unstuck Guide</h2>
      
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; margin-bottom: 20px;">
        ${eg.contacts.map(c => `
          <div style="background: #fef2f2; padding: 12px; border-radius: 8px; border: 1px solid #fecaca; display: flex; justify-content: space-between; align-items: center;">
            <div>
              <div style="font-weight: 700; color: #991b1b; font-size: 14px;">${c.country}: ${c.number}</div>
              <div style="font-size: 12px; color: #7f1d1d;">${c.desc}</div>
            </div>
            ${c.gmaps ? `<a href="${c.gmaps}" target="_blank" class="action-btn orange" style="font-size: 10px; padding: 2px 6px;"><i class="fa-solid fa-location-arrow"></i> GPS</a>` : ''}
          </div>
        `).join('')}
      </div>

      <div class="info-block" style="background: #fffbeb; border: 1px solid #fde68a;">
        <div class="info-block-title" style="color: #b45309;"><i class="fa-solid fa-snowflake"></i> How to Get Unstuck in Deep Snow (6 Steps):</div>
        <ol style="margin: 0; padding-left: 20px; font-size: 0.88rem; color: #78350f;">
          ${eg.unstuckSteps.map(s => `<li style="margin-bottom: 6px;">${s}</li>`).join('')}
        </ol>
      </div>

      <div class="info-block" style="background: #f8fafc;">
        <div class="info-block-title"><i class="fa-solid fa-triangle-exclamation"></i> Winter Driving Do's & Don'ts:</div>
        <ul style="margin: 0; padding-left: 20px; font-size: 0.88rem; color: #334155;">
          ${eg.dosAndDonts.map(d => `<li style="margin-bottom: 4px;">${d}</li>`).join('')}
        </ul>
      </div>
    `;
    container.appendChild(emergencyCard);
  }

  // 4. Packing Checklist Section
  if (payload.packingChecklist) {
    const packingCard = document.createElement('div');
    packingCard.id = 'packing-section';
    packingCard.className = 'day-card';
    packingCard.style.borderLeft = '4px solid #16a34a';
    packingCard.innerHTML = `
      <h2 style="margin-top:0; color: #16a34a;"><i class="fa-solid fa-suitcase"></i> Comprehensive Arctic Packing Checklist</h2>
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 15px;">
        ${payload.packingChecklist.map(cat => `
          <div style="background: #f0fdf4; padding: 15px; border-radius: 10px; border: 1px solid #bbf7d0;">
            <h4 style="margin: 0 0 10px 0; color: #15803d;"><i class="fa-solid fa-check-double"></i> ${cat.cat}</h4>
            <ul style="list-style: none; padding: 0; margin: 0; font-size: 0.85rem; color: #166534;">
              ${cat.items.map(item => `
                <li style="margin-bottom: 6px; display: flex; align-items: center; gap: 8px;">
                  <input type="checkbox" style="cursor: pointer;">
                  <span>${item}</span>
                </li>
              `).join('')}
            </ul>
          </div>
        `).join('')}
      </div>
    `;
    container.appendChild(packingCard);
  }
}
