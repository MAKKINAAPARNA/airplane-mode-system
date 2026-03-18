// frappe.ready(function() {
// 	// bind events here
// 	frappe.web_form.on("form_rendered", function() {
// 		// Custom logic after form is rendered
// 	});
// });	

frappe.ready(function() {
  // Helper for URL parameters
  function getUrlParameter(name) {
    name = name.replace(/[\[]/, '\\[').replace(/[\]]/, '\\]');
    var regex = new RegExp('[\\?&]' + name + '=([^&#]*)');
    var results = regex.exec(location.search);
    return results === null ? '' : decodeURIComponent(results[1].replace(/\+/g, ' '));
  }

  var flight = getUrlParameter('flight');
  var flight_price = getUrlParameter('flight_price');

  if (flight) {
    frappe.web_form.set_value('flight', flight);
  }
  if (flight_price) {
    frappe.web_form.set_value('flight_price', flight_price);
  }

  // Make both fields read-only
  frappe.web_form.set_df_property('flight', 'read_only', 1);
  frappe.web_form.set_df_property('flight_price', 'read_only', 1);
});


