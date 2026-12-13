  - name: dim_customer
    description: "Customer dimension containing customer details and preferred address information."
    columns:
      - name: customer_id
        description: "Unique identifier assigned to each customer."
        tests:
          - unique
          - not_null

      - name: customer_key
        description: "Hashed customer identifier generated using MD5 for analytical purposes."

      - name: first_name
        description: "First name of the customer."

      - name: last_name
        description: "Last name of the customer."

      - name: full_name
        description: "Combined and trimmed first and last name of the customer."

      - name: email
        description: "Email address associated with the customer."

      - name: phone
        description: "Phone number associated with the customer."

      - name: signup_date
        description: "Date the customer registered on the retail platform."

      - name: is_active
        description: "Indicates whether the customer account is active."

      - name: address_type
        description: "Type of address selected as the customer's preferred address."

      - name: city
        description: "City associated with the customer's selected address."

      - name: state
        description: "State associated with the customer's selected address."

      - name: country
        description: "Country associated with the customer's selected address."

      - name: postal_code
        description: "Postal code associated with the customer's selected address."

      - name: created_at
        description: "Timestamp when the customer record was created."

      - name: updated_at
        description: "Timestamp when the customer record was last updated."