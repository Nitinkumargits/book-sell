// ======================
// Testimonials rotation (optional)
// ======================
function initTestimonials() {
  const cards = document.querySelectorAll('.testimonial-card');
  if (!cards.length) return;

  // If you want ALL to show, don’t hide any cards here.
  // If you still want one highlighted, just toggle a highlight class:
  let index = 0;
  function show(i) {
    cards.forEach((card, idx) => card.classList.toggle('highlight', idx === i));
  }
  setInterval(() => {
    index = (index + 1) % cards.length;
    show(index);
  }, 5000);
}

// ======================
// Add other init functions (navigation, hover, etc.)
// ======================
// function initNavigation() { ... }
// function initBookHover() { ... }
// etc.

// ======================
// DOM ready
// ======================
document.addEventListener('DOMContentLoaded', () => {
  console.log('Dashboard loaded');

  // Call your existing init functions here:
  initTestimonials();
  // initNavigation();
  // initBookHover();
  // initScrollAnimations();
  // initFloatingBooks();

  // ======================
  // Cart example snippet
  // ======================
  const cartItemsList = document.getElementById('cart-items-list');

  // Example: dynamically add one cart item (replace with your own logic)
  if (cartItemsList) {
    const cartItem = document.createElement('div');
    cartItem.classList.add('cart-item');

    cartItem.innerHTML = `
      <div class="cart-product">
          <div class="cart-product-image">
              <i class="fas fa-book"></i>
          </div>
          <div class="cart-product-details">
              <h4>Sample Book Title</h4>
              <p>Computer Science</p>
          </div>
      </div>
      <div class="cart-price">$19.99</div>
      <div class="cart-quantity">
          <div class="quantity-controls">
              <button class="quantity-btn decrease-btn">-</button>
              <input type="number" class="quantity-input" value="1">
              <button class="quantity-btn increase-btn">+</button>
          </div>
      </div>
    `; 
    cartItemsList.appendChild(cartItem);
  }

});
document.addEventListener('DOMContentLoaded', function() {
  const menuToggle = document.querySelector('.mobile-menu-toggle');
  const navLinks = document.querySelector('.nav-links');

  if (menuToggle && navLinks) {
    menuToggle.addEventListener('click', function () {
      navLinks.classList.toggle('open');
    });
  }
});
// Live photo preview for sell form
document.addEventListener('DOMContentLoaded', () => {
  const photoInput = document.getElementById('photo');
  const preview = document.getElementById('photo-preview');

  if (photoInput && preview) {
    photoInput.addEventListener('change', () => {
      const file = photoInput.files[0];
      if (file) {
        const reader = new FileReader();
        reader.onload = e => {
          preview.innerHTML = `<img src="${e.target.result}" alt="Book Photo" style="max-width:150px;border-radius:6px;">`;
        };
        reader.readAsDataURL(file);
      } else {
        preview.innerHTML = `<i class="fas fa-image"></i> <span>No photo selected</span>`;
      }
    });
  }
});


                    (function(){
	function updateHeader(count){
		var el = document.getElementById('header-cart-count') || document.querySelector('.cart-count');
		if (el) el.textContent = count;
	}
	function attach(){
		var buttons = Array.prototype.slice.call(document.querySelectorAll('.add-to-cart'));
		buttons.forEach(function(btn){
			btn.addEventListener('click', function(e){
				e.preventDefault();
				var id = btn.getAttribute('data-id');
				var title = btn.getAttribute('data-title');
				var price = btn.getAttribute('data-price');
				fetch('/cart/add', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({id:id, title:title, price:price, qty:1})})
				.then(function(r){ return r.json(); })
				.then(function(d){ if (d && d.ok){ updateHeader(d.count); btn.textContent = 'Added'; setTimeout(function(){ btn.textContent='Add to Cart'; }, 1000);} });
			});
		});
	}
	document.addEventListener('DOMContentLoaded', attach);
})();
