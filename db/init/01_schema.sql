
CREATE TABLE customers (
    customer_id VARCHAR(20) PRIMARY KEY,
    full_name VARCHAR(150) NOT NULL,
    email VARCHAR(150) NOT NULL,
    country CHAR(2) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE accounts (
    account_id VARCHAR(20) PRIMARY KEY,
    customer_id VARCHAR(20) NOT NULL
        REFERENCES customers(customer_id),
    currency CHAR(3) NOT NULL,
    account_type VARCHAR(30) NOT NULL,

    UNIQUE (account_id, customer_id)
);

CREATE TABLE merchants (
    merchant_id VARCHAR(20) PRIMARY KEY,
    merchant_name VARCHAR(150) NOT NULL,
    category VARCHAR(50) NOT NULL
);

CREATE TABLE transactions (
    transaction_id UUID PRIMARY KEY,

    customer_id VARCHAR(20) NOT NULL,
    account_id VARCHAR(20) NOT NULL,
    merchant_id VARCHAR(20),

    transaction_type VARCHAR(20) NOT NULL,
    amount BIGINT NOT NULL CHECK (amount > 0),
    currency CHAR(3) NOT NULL,
    channel VARCHAR(30) NOT NULL,
    status VARCHAR(20) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL,

    FOREIGN KEY (account_id, customer_id)
        REFERENCES accounts(account_id, customer_id),

    FOREIGN KEY (merchant_id)
        REFERENCES merchants(merchant_id),

    CHECK (
        transaction_type IN (
            'payment', 'transfer', 'withdrawal', 'deposit'
        )
    ),

    CHECK (
        status IN ('successful', 'failed', 'reversed')
    ),

    CHECK (
        (transaction_type = 'payment' AND merchant_id IS NOT NULL)
        OR
        (transaction_type <> 'payment' AND merchant_id IS NULL)
    )
);

CREATE INDEX idx_transactions_customer
    ON transactions(customer_id);

CREATE INDEX idx_transactions_created_at
    ON transactions(created_at);

CREATE INDEX idx_transactions_status
    ON transactions(status);

