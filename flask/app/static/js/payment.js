// JavaScript for interactive functionalities such as handling form submissions, fetching search results, etc.
document.addEventListener('DOMContentLoaded', function() {
  const searchForm = document.getElementById('search-form');
  const paymentForm = document.getElementById('payment-form');
  const hotelList = document.getElementById('hotel-list');

  searchForm.addEventListener('submit', function(event) {
    event.preventDefault();
    const location = document.getElementById('location').value;
    const checkIn = document.getElementById('check-in').value;
    const checkOut = document.getElementById('check-out').value;
    
    // Simulate fetching search results from server
    const searchResults = [
      { name: 'Hotel 1', price: '$100', rating: '4.5', image: 'hotel1.jpg' },
      { name: 'Hotel 2', price: '$120', rating: '4.7', image: 'hotel2.jpg' },
      { name: 'Hotel 3', price: '$150', rating: '4.3', image: 'hotel3.jpg' }
    ];

    // Display search results
    hotelList.innerHTML = '';
    searchResults.forEach(hotel => {
      const hotelItem = document.createElement('div');
      hotelItem.classList.add('hotel-item');
      hotelItem.innerHTML = `
        <img src="${hotel.image}" alt="${hotel.name}">
        <div class="hotel-details">
          <h3>${hotel.name}</h3>
          <p>Price: ${hotel.price}</p>
          <p>Rating: ${hotel.rating}</p>
          <button class="book-now">Book Now</button>
        </div>
      `;
      hotelList.appendChild(hotelItem);
    });
  });

  paymentForm.addEventListener('submit', function(event) {
    event.preventDefault();
    // Process payment logic
    alert('Payment successful!');
  });
});