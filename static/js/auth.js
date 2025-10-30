(function () {
	function onReady(fn) {
		if (document.readyState !== 'loading') {
			fn();
		} else {
			document.addEventListener('DOMContentLoaded', fn);
		}
	}

	onReady(function () {
		var firstInput = document.querySelector('form input, form select, form textarea');
		if (firstInput && typeof firstInput.focus === 'function') {
			try { firstInput.focus(); } catch (e) {}
		}
	});
})();
