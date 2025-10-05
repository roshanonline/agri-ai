import React, { useState } from "react";
import axios from 'axios';
import PreHeader from "../../components/preheader/preheader";
import Header from "../../components/Header/Header";
import Footer from "../../components/Footer/footer";

const Disease = () => {
  const [photo, setPhoto] = useState([]);
  const [load, setLoad] = useState(false);
  const [prediction, setPrediction] = useState("");
  const [lang, setLang] = useState("en");

  // let url = "http://127.0.0.1:3001/wheatDisease/" + lang;
  // let form = new FormData();
  // form.append("file", photo[0]);

  // function onClick() {
  //   try {
  //     fetch(url, {
  //       method: "post",
  //       headers: {
  //         "Access-Control-Allow-Origin": "*"
  //       },
  //       body: form
  //     })
  //       .then((response) => response.json())
  //       .then((data) => {
  //         let main_data = data["data"];
  //         setPrediction(main_data["prediction"]);
  //         console.log("res", data); // gives SyntaxError: Unexpected end of input
  //       })
  //       .catch((error) => {
  //         console.log(error);
  //       });
  //   } catch (e) {
  //     console.log(e);
  //   }
  // }

  const getData = async (e) => {
    e?.preventDefault();
    if(document.getElementById('image').files.length > 0){
      setLoad(true);
      setPrediction("");
      try {
        const data = new FormData();
        data.append('image', document.getElementById('image').files[0]);
        // POST to the backend /disease endpoint which returns JSON (or an informative error)
        const res = await axios.post("http://localhost:3001/disease", data);
        // If backend returned a prediction field, show it; otherwise show the whole response
        if (res.data && res.data.prediction) {
          setPrediction(res.data.prediction);
        } else if (res.data && res.data.error) {
          setPrediction(`Error: ${res.data.message || res.data.error}`);
        } else {
          setPrediction(JSON.stringify(res.data, null, 2));
        }
      } catch (error) {
        setPrediction(`Error: ${error.response?.data?.message || error.message || 'Failed to get prediction'}`);
      } finally {
        setLoad(false);
      }
    }else{
      alert("No image uploaded!");
    }
  }

  return (
    <>
      <PreHeader />
      <Header />
      <section className="">
        <div className="grid place-items-center my-14  ">
          <div className="container bg-gray-100  p-10 grid place-items-center my-14 ">
            <p className="text-2xl font-medium text-green-600 my-12">
              Upload Rice Plant Image for Disease Analysis
              <br />
            </p>
            <div className="flex flex-row space-x-3 my-10">
              <div></div>
              <div className="ml-16 ">
               
              </div>
              <div className="ml-16">
               
              </div>
              <div className="ml-16 ">
                
              </div>
            </div>
            <p className="title">Select Rice Plant Image:</p>
            <p className="text-sm text-gray-600 mb-2">Upload a clear image of rice plant leaves for best results</p>
            <div className=" m-6">
              <input
                id="image"
                type="file"
                onChange={(e) => setPhoto([e.target.files[0]])}
              />
            </div>
            <button
              onClick={getData}
              type="button"
              className="inline-block px-6 py-2.5 bg-green-600 text-white font-medium text-xs leading-tight uppercase rounded shadow-md hover:bg-blue-700 hover:shadow-lg focus:bg-blue-700 focus:shadow-lg focus:outline-none focus:ring-0 active:bg-blue-800 active:shadow-lg transition duration-150 ease-in-out"
              disabled={load}
            >
              {load ? 'Predicting...' : 'Get Prediction'}
            </button>
            {photo && photo.length > 0 && (
              <div className="my-4">
                <p className="title">Preview:</p>
                <img
                  src={URL.createObjectURL(photo[0])}
                  alt="preview"
                  style={{ maxWidth: 300, maxHeight: 300 }}
                />
              </div>
            )}
            {prediction && (
              <div className="my-6 text-center">
                <p className="font-bold">Result:</p>
                {prediction.startsWith('Error:') ? (
                  <pre style={{ whiteSpace: 'pre-wrap', textAlign: 'left', color: 'red' }}>{prediction}</pre>
                ) : (
                  <div>
                    <h3 className="text-xl font-semibold text-green-600">Disease: {prediction}</h3>
                    <div className="mt-4">
                      {prediction === 'bacterial_leaf_blight' && (
                        <div>
                          <h4 className="font-bold">About Bacterial Leaf Blight:</h4>
                          <p>A serious bacterial disease that causes grayish-green to white lesions along leaf veins.</p>
                          <h4 className="font-bold mt-2">Treatment:</h4>
                          <ul className="list-disc list-inside">
                            <li>Use disease-free seeds</li>
                            <li>Practice crop rotation</li>
                            <li>Apply copper-based bactericides</li>
                          </ul>
                        </div>
                      )}
                      {prediction === 'brown_spot' && (
                        <div>
                          <h4 className="font-bold">About Brown Spot:</h4>
                          <p>A fungal disease causing oval-shaped brown lesions on leaves.</p>
                          <h4 className="font-bold mt-2">Treatment:</h4>
                          <ul className="list-disc list-inside">
                            <li>Use balanced fertilization</li>
                            <li>Apply fungicides</li>
                            <li>Maintain proper water management</li>
                          </ul>
                        </div>
                      )}
                      {prediction === 'leaf_smut' && (
                        <div>
                          <h4 className="font-bold">About Leaf Smut:</h4>
                          <p>A fungal infection causing black, powdery spores in linear lesions on leaves.</p>
                          <h4 className="font-bold mt-2">Treatment:</h4>
                          <ul className="list-disc list-inside">
                            <li>Use clean, disease-free seeds</li>
                            <li>Apply fungicides preventively</li>
                            <li>Practice field sanitation</li>
                          </ul>
                        </div>
                      )}
                    </div>
                  </div>
                )}
              </div>
            )}
            {/*{handleResponse && <p className={handleResponse.isSuccess ? "success" : "error"}>{handleResponse.message}</p>}*/}

            <p className="title" style={{ marginTop: 30 }}>
              Uploaded Image:
            </p>
          </div>
        </div>

        {prediction && (
          <div className="grid place-items-center my-14 text-center">
            <div className="max-w-2xl mx-auto p-4 bg-white rounded shadow">
              <p className="font-bold my-3 text-xl">
                {prediction.startsWith('Error:') ? 'Error' : 'Disease Prediction Result:'}
              </p>
              <p className={`text-lg ${prediction.startsWith('Error:') ? 'text-red-600' : 'text-green-600'}`}>
                {prediction}
              </p>
            </div>
          </div>
        )}
      </section>
      <Footer />
    </>
  );
};

export default Disease;