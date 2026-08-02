/* ==========================================================================
   SWEETCRAFT BAKERY - INTERACTIVE CLIENT ENGINE
   ========================================================================== */

document.addEventListener('DOMContentLoaded', function() {
  initToasts();
  initQuickViewModal();
  initCakeBuilder();
  initCartAjax();
  initStarRatings();
  initMobileNav();
});

/* 1. Toast Notifications */
function showToast(message, type = 'success') {
  let container = document.querySelector('.toast-container');
  if (!container) {
    container = document.createElement('div');
    container.className = 'toast-container';
    document.body.appendChild(container);
  }

  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;
  toast.innerHTML = `<span>${message}</span>`;
  
  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(100%)';
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}

function initToasts() {
  // Automatically convert server Django messages into toasts if present
  const serverMessages = document.querySelectorAll('.server-message-item');
  serverMessages.forEach(msg => {
    showToast(msg.textContent.trim(), msg.dataset.type || 'success');
  });
}

/* 2. Quick View Modal */
function initQuickViewModal() {
  const modalBackdrop = document.getElementById('quickViewModal');
  if (!modalBackdrop) return;

  const closeBtn = modalBackdrop.querySelector('.modal-close');
  if (closeBtn) {
    closeBtn.addEventListener('click', () => {
      modalBackdrop.classList.remove('active');
    });
  }

  modalBackdrop.addEventListener('click', (e) => {
    if (e.target === modalBackdrop) {
      modalBackdrop.classList.remove('active');
    }
  });

  document.querySelectorAll('.btn-quickview').forEach(button => {
    button.addEventListener('click', function(e) {
      e.preventDefault();
      const cakeId = this.dataset.id;
      fetch(`/api/quickview/${cakeId}/`)
        .then(res => res.json())
        .then(data => {
          document.getElementById('modalCakeName').textContent = data.name;
          document.getElementById('modalCakeCategory').textContent = data.category;
          document.getElementById('modalCakePrice').textContent = `₹${data.price}`;
          document.getElementById('modalCakeFlavor').textContent = data.flavor;
          document.getElementById('modalCakeDesc').textContent = data.description;
          document.getElementById('modalCakeImg').src = `/static/image/${data.image}`;
          document.getElementById('modalCakeIdInput').value = data.id;

          modalBackdrop.classList.add('active');
        })
        .catch(err => {
          console.error("Quickview Error:", err);
          showToast("Failed to load cake details.", "error");
        });
    });
  });
}

/* 3. Custom Cake Builder Engine */
function initCakeBuilder() {
  const builderForm = document.getElementById('customCakeForm');
  if (!builderForm) return;

  const tierBtns = builderForm.querySelectorAll('.tier-select');
  const flavorBtns = builderForm.querySelectorAll('.flavor-select');
  const frostingBtns = builderForm.querySelectorAll('.frosting-select');
  const priceDisplay = document.getElementById('builderEstimatedPrice');
  const cakeStage = document.getElementById('cakeStagePreview');

  let state = {
    tiers: 1,
    flavor: 'Chocolate Fudge',
    frosting: 'Buttercream',
    basePrice: 500
  };

  function updatePreview() {
    // Tiers
    state.tiers = parseInt(builderForm.querySelector('input[name="tiers"]:checked')?.value || '1');
    state.flavor = builderForm.querySelector('input[name="flavor"]:checked')?.value || 'Chocolate Fudge';
    state.frosting = builderForm.querySelector('input[name="frosting"]:checked')?.value || 'Buttercream';

    // Update label highlight state
    builderForm.querySelectorAll('.option-btn').forEach(label => {
      const radio = label.querySelector('input[type="radio"]');
      if (radio && radio.checked) {
        label.classList.add('selected');
      } else if (radio) {
        label.classList.remove('selected');
      }
    });

    // Render Tiers
    if (cakeStage) {
      cakeStage.innerHTML = '';
      for (let i = 1; i <= state.tiers; i++) {
        const tier = document.createElement('div');
        tier.className = `cake-tier tier-${i}`;
        
        // Dynamic flavor color styling
        let color = '#5C2C16';
        if (state.flavor.includes('Vanilla')) color = '#FDF6E3';
        if (state.flavor.includes('Red Velvet')) color = '#8B0000';
        if (state.flavor.includes('Mango')) color = '#FFB300';
        if (state.flavor.includes('Strawberry')) color = '#FF69B4';

        tier.style.background = color;
        tier.style.color = (color === '#FDF6E3' || color === '#FFB300') ? '#333' : '#FFF';
        tier.textContent = `Layer ${i}`;
        cakeStage.appendChild(tier);
      }
    }

    // Price calculation
    const calculated = state.basePrice + ((state.tiers - 1) * 350);
    if (priceDisplay) {
      priceDisplay.textContent = `₹${calculated}`;
    }
  }

  builderForm.querySelectorAll('input[type="radio"], input[type="checkbox"]').forEach(input => {
    input.addEventListener('change', updatePreview);
  });

  updatePreview();
}

/* 4. Cart AJAX Operations */
function initCartAjax() {
  document.querySelectorAll('.ajax-add-cart').forEach(form => {
    form.addEventListener('submit', function(e) {
      e.preventDefault();
      const formData = new FormData(this);
      
      fetch('/cart/add/', {
        method: 'POST',
        body: formData,
        headers: {
          'X-Requested-With': 'XMLHttpRequest'
        }
      })
      .then(res => res.json())
      .then(data => {
        if (data.status === 'success') {
          showToast(data.message, 'success');
          // Update cart badge
          const badge = document.querySelector('.cart-badge-count');
          if (badge) {
            badge.textContent = data.cart_data.total_items;
          }
        }
      })
      .catch(err => {
        showToast('Error adding to cart', 'error');
      });
    });
  });
}

/* 5. Interactive Star Rating Selector */
function initStarRatings() {
  const ratingInputs = document.querySelectorAll('.star-rating-select input');
  ratingInputs.forEach(input => {
    input.addEventListener('change', function() {
      const val = this.value;
      const label = document.getElementById('selectedRatingText');
      if (label) label.textContent = `${val} Stars`;
    });
  });
}

/* 6. Mobile Navigation Toggle */
function initMobileNav() {
  const toggleBtn = document.getElementById('mobileNavToggle');
  const navMenu = document.querySelector('.nav-menu');
  if (toggleBtn && navMenu) {
    toggleBtn.addEventListener('click', () => {
      navMenu.classList.toggle('active');
      navMenu.style.display = navMenu.classList.contains('active') ? 'flex' : '';
      navMenu.style.flexDirection = 'column';
      navMenu.style.position = 'absolute';
      navMenu.style.top = '100%';
      navMenu.style.left = '0';
      navMenu.style.width = '100%';
      navMenu.style.background = '#FFF';
      navMenu.style.padding = '20px';
      navMenu.style.boxShadow = '0 10px 20px rgba(0,0,0,0.1)';
    });
  }
}

/* 7. Payment Box Switcher */
function togglePaymentBoxes(type) {
  const upiBox = document.getElementById('payBoxUpi');
  const cardBox = document.getElementById('payBoxCard');
  const codBox = document.getElementById('payBoxCod');

  if (upiBox) upiBox.style.display = (type === 'upi') ? 'flex' : 'none';
  if (cardBox) cardBox.style.display = (type === 'card') ? 'block' : 'none';
  if (codBox) codBox.style.display = (type === 'cod') ? 'block' : 'none';
}

