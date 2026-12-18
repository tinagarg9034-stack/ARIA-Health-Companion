ARIA.renderShell('emergency');
let c = [];

function renderContacts() {

  document.getElementById(
    'contacts'
  ).innerHTML =
    c.map(x => `
      <div class="contact-row">

        <div class="av">
          ${x.name
            .split(' ')
            .map(s => s[0])
            .slice(0,2)
            .join('')}
        </div>

        <div class="info">

          <div class="nm">
            ${x.name}
          </div>

          <div class="rl">
            ${x.relationship}
          </div>

        </div>

        <a
          href="tel:${x.phone}"
          class="btn"
        >
          📞 Call
        </a>

      </div>
    `).join('');
}
async function loadContacts() {

  try {

    const response =
      await apiFetch(
        "/emergency/emergency/contacts"
      );

    console.log(response);

    c =
      response.data || [];

    renderContacts();

  } catch (error) {

    console.error(
      "Emergency Contacts Error:",
      error
    );

    ARIA.toast(
      "Failed to load contacts",
      "error"
    );
  }
}
loadContacts();
