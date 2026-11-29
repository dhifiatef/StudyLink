// Study Link Agency - Interactive Main JS
document.addEventListener('DOMContentLoaded', () => {
  // 1. Mobile Sidebar Toggle
  const mobileToggle = document.getElementById('mobileMenuToggle');
  const sidebar = document.querySelector('.sidebar');
  if (mobileToggle && sidebar) {
    mobileToggle.addEventListener('click', () => {
      sidebar.classList.toggle('open');
    });
  }

  // 2. Chained University -> Program Dropdown via AJAX
  const uniSelect = document.getElementById('university_select');
  const progSelect = document.getElementById('program_select');
  if (uniSelect && progSelect) {
    uniSelect.addEventListener('change', async (e) => {
      const uniId = e.target.value;
      if (!uniId) {
        progSelect.innerHTML = '<option value="">Select University First</option>';
        return;
      }
      try {
        progSelect.innerHTML = '<option value="">Loading programs...</option>';
        const res = await fetch(`/universities/api/${uniId}/programs/`);
        const programs = await res.json();
        if (programs.length === 0) {
          progSelect.innerHTML = '<option value="">No programs available for this university</option>';
        } else {
          progSelect.innerHTML = '<option value="">Select Program</option>';
          programs.forEach((p) => {
            const opt = document.createElement('option');
            opt.value = p.id;
            opt.textContent = `${p.name} (${p.degree_level}) - ${p.currency} ${p.tuition_fee}`;
            progSelect.appendChild(opt);
          });
        }
      } catch (err) {
        console.error('Error fetching programs:', err);
        progSelect.innerHTML = '<option value="">Error loading programs</option>';
      }
    });
  }

  // 3. Modals handling
  window.openModal = function(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) modal.classList.add('open');
  };

  window.closeModal = function(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) modal.classList.remove('open');
  };

  document.querySelectorAll('.modal-backdrop').forEach((backdrop) => {
    backdrop.addEventListener('click', (e) => {
      if (e.target === backdrop) {
        backdrop.classList.remove('open');
      }
    });
  });

  // 4. Auto dismiss alerts after 5 seconds
  setTimeout(() => {
    document.querySelectorAll('.alert').forEach((el) => {
      el.style.transition = 'opacity 0.5s ease';
      el.style.opacity = '0';
      setTimeout(() => el.remove(), 500);
    });
  }, 6000);
});
