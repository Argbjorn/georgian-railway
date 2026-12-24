// Proper names of trains from data/train_names.yaml. Hugo renders them into #train-names on the home
// page (layouts/partials/train-names-json.html) in the page language.
const element = document.getElementById('train-names');
const trainNames = (element && JSON.parse(element.textContent)) || {};

export function trainName(ref) {
    return trainNames[ref] || '';
}
