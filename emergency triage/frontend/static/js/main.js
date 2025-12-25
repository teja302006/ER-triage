// Simple client-side validation (optional)
document.addEventListener('DOMContentLoaded', function(){
  const form = document.getElementById('triage-form');
  if(!form) return;
  form.addEventListener('submit', function(e){
    // basic checks
    const score = parseFloat(form.symptom_score.value || '0');
    if(score < 0 || score > 10){
      alert('Symptom score must be between 0 and 10');
      e.preventDefault();
    }
  });
});
