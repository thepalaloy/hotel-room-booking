const form = document.querySelector('form');
form.addEventListener('submit', (e) => {
    e.preventDefault();
    let isValid = true;
    const firstName = document.getElementById('fname');
    const lastName = document.getElementById('lname');
    const email = document.getElementById('email');
    const phone = document.getElementById('phone');
    const password = document.getElementById('pwd');
    const citizenID = document.getElementById('cid');
    const postCode = document.getElementById('pcode');
    const address = document.getElementById('address');
    const country = document.getElementById('country');
    const city = document.getElementById('city');
    const dob = document.getElementById('dob');
    const username = document.getElementById('uname');

    if (firstName.value.length < 1) {
        isValid = false;
        firstName.style.border = '1px solid red';
    } else {
        firstName.style.border = '';
    }

    if (lastName.value.length < 1) {
        isValid = false;
        lastName.style.border = '1px solid red';
    } else {
        lastName.style.border = '';
    }

    if (!validateEmail(email.value)) {
        isValid = false;
        email.style.border = '1px solid red';
    } else {
        email.style.border = '';
    }

    if (!validatePhone(phone.value)) {
        isValid = false;
        phone.style.border = '1px solid red';
    } else {
        phone.style.border = '';
    }

    if (password.value.length < 8) {
        isValid = false;