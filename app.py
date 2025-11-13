from flask import Flask,render_template,request
import pickle
import numpy as np

popular_df = pickle.load(open('model/popular.pkl','rb'))
pt = pickle.load(open('model/pt.pkl','rb'))
books = pickle.load(open('model/books.pkl','rb'))
similarity_scores = pickle.load(open('model/similarity_scores.pkl','rb'))

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html',
                           book_name = list(popular_df['Book-Title'].values),
                           author=list(popular_df['Book-Author'].values),
                           image=list(popular_df['Image-URL-M'].values),
                           votes=list(popular_df['num_ratings'].values),
                           rating=list(popular_df['avg_rating'].values)
                           )

def get_all_books():
    all_books = []
    for title in pt.index:
        temp = books[books['Book-Title'] == title].drop_duplicates('Book-Title')
        all_books.append({
            'title': title,
            'author': temp['Book-Author'].values[0],
            'image': temp['Image-URL-M'].values[0]
        })
    return all_books


@app.route('/recommend')
def recommend_ui():
    all_books = get_all_books()
    return render_template('recommend.html', all_books=all_books)


@app.route('/recommend_books', methods=['POST'])
def recommend():
    user_input = request.form.get('user_input')
    index = np.where(pt.index == user_input)[0][0]
    similar_items = sorted(
        list(enumerate(similarity_scores[index])),
        key=lambda x: x[1],
        reverse=True
    )[1:5]

    data = []
    for i in similar_items:
        temp_df = books[books['Book-Title'] == pt.index[i[0]]].drop_duplicates('Book-Title')
        item = [
            temp_df['Book-Title'].values[0],
            temp_df['Book-Author'].values[0],
            temp_df['Image-URL-M'].values[0],
        ]
        data.append(item)

    # Include all_books and selected book
    all_books = []
    for title in pt.index:
        temp = books[books['Book-Title'] == title].drop_duplicates('Book-Title')
        all_books.append({
            'title': title,
            'author': temp['Book-Author'].values[0],
            'image': temp['Image-URL-M'].values[0]
        })

    return render_template('recommend.html', data=data, all_books=all_books, selected_book=user_input)



if __name__ == '__main__':
    app.run(debug=True)