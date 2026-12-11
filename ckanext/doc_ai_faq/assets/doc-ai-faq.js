/* Dataset form, DOC-AI-FAQ box: shows only the question picked in the dropdown. */
this.ckan.module("doc-ai-faq-rows", function ($) {
  return {
    initialize: function () {
      var rows = this.el.find(".doc-ai-faq-row");
      var pick = this.el.find("#field-doc-ai-pick");
      this.el.addClass("doc-ai-faq-js"); // shows the dropdown, see doc-ai-faq.css
      function show() {
        rows.each(function (i) {
          this.hidden = String(i) !== pick.val();
        });
      }
      // keep the dropdown text in step with the edited question
      rows.find("input[type=text]").on("input", function () {
        var i = rows.index($(this).closest(".doc-ai-faq-row"));
        if (this.value.trim() && i < rows.length - 1) {
          pick.find("option").eq(i).text(i + 1 + ". " + this.value);
        }
      });
      pick.on("change", show);
      show();
    },
  };
});
