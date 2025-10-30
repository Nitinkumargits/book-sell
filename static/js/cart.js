(function(){
	function fmt(n){return '$' + Number(n).toFixed(2);}
	function q(sel){return document.querySelector(sel);} 
	function qa(sel){return Array.prototype.slice.call(document.querySelectorAll(sel));}

	function render(items){
		var list = q('#cart-items-list');
		if (!list) return;
		list.innerHTML = '';
		if (!items || !items.length){
			list.innerHTML = '<div class="empty-cart-message"><i class="fas fa-shopping-cart"></i><h3>Your cart is empty</h3><p>Browse our textbooks and add some items to your cart</p><a href="' + (window.cartShopUrl||'#books') + '" class="btn btn-primary">Shop Textbooks</a></div>';
			q('#checkout-button') && (q('#checkout-button').disabled = true);
			q('#cart-subtotal') && (q('#cart-subtotal').textContent = fmt(0));
			q('#cart-total') && (q('#cart-total').textContent = fmt(0));
			return;
		}

		var subtotal = 0;
		items.forEach(function(it){
			subtotal += Number(it.price) * Number(it.qty||1);
			var row = document.createElement('div');
			row.className = 'cart-item';
			row.innerHTML = '\n      <div class="cart-product">\n          <div class="cart-product-image">\n              <i class="fas fa-book"></i>\n          </div>\n          <div class="cart-product-details">\n              <h4>' + it.title + '</h4>\n              <p>Qty: ' + (it.qty||1) + '</p>\n          </div>\n      </div>\n      <div class="cart-price">' + fmt(it.price) + '</div>\n      <div class="cart-quantity">' + (it.qty||1) + '</div>\n      <div class="cart-subtotal">' + fmt(Number(it.price)*(it.qty||1)) + '</div>\n      <div class="cart-remove"><button class="btn btn-outline" data-remove-id="' + it.id + '">Remove</button></div>\n    ';
			list.appendChild(row);
		});
		q('#checkout-button') && (q('#checkout-button').disabled = false);
		q('#cart-subtotal') && (q('#cart-subtotal').textContent = fmt(subtotal));
		q('#cart-total') && (q('#cart-total').textContent = fmt(subtotal));

		qa('[data-remove-id]').forEach(function(btn){
			btn.addEventListener('click', function(){
				fetch('/cart/remove', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({id: btn.getAttribute('data-remove-id')})})
				.then(r=>r.json()).then(function(){
					load();
					updateHeaderCount();
				});
			});
		});
	}

	function updateHeaderCount(){
		fetch('/cart/data').then(r=>r.json()).then(function(d){
			var count = (d && d.count) || 0;
			var el = document.getElementById('header-cart-count') || document.querySelector('.cart-count');
			if (el) el.textContent = count;
		});
	}

	function load(){
		fetch('/cart/data').then(r=>r.json()).then(function(d){ render((d && d.items)||[]); });
	}

	document.addEventListener('DOMContentLoaded', function(){
		load();
		updateHeaderCount();
		var clearBtn = document.getElementById('clear-cart');
		if (clearBtn){ clearBtn.addEventListener('click', function(){ fetch('/cart/clear', {method:'POST'}).then(function(){ load(); updateHeaderCount(); }); }); }
	});
})();